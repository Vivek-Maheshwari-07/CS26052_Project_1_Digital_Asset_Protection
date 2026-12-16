<#
Build (and optionally push) the Hugging Face Space that runs the backend.

Default: a Docker Space (app/, Dockerfile, requirements.txt, README.md). Docker Spaces and free CPU Spaces need a Hugging Face PRO account
(checked 16 Dec 2026); without PRO use docs/deployment/DEPLOY_ORACLE.md instead. Add -Gradio to build a Gradio-SDK Space that runs space_app.py
(serves the FastAPI app on port 7860; not yet run on Hugging Face). The Space needs ONLY those few files. The backend folder also holds
venv, tests, uploads and results, which must never be pushed, so this script copies just what is needed into a clean folder.

  1. Build the folder only (nothing is sent anywhere):
       powershell -ExecutionPolicy Bypass -File deploy\hf\deploy_space.ps1

  2. Build it, clone your Space, copy the files in, commit and push (Hugging Face asks for your username and a Write token):
       powershell -ExecutionPolicy Bypass -File deploy\hf\deploy_space.ps1 -SpaceUrl https://huggingface.co/spaces/USER/NAME -Push

Run it from a checkout of the main branch (git checkout main; git pull) so the final code is what gets deployed.
Every push rebuilds the Space, and a rebuild or restart wipes the uploaded images (see docs/deployment/DEPLOY_HF.md).
#>
param(
    [string]$SpaceUrl = "",
    [string]$Out = (Join-Path $env:USERPROFILE "hf-space"),
    [switch]$Push,
    [switch]$AllowBranch,
    [switch]$Gradio
)

$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$backend = Join-Path $repo "backend"

function Invoke-Git {
    param([string]$Dir, [string[]]$GitArgs)
    & git -C $Dir @GitArgs
    if ($LASTEXITCODE -ne 0) { throw "git $($GitArgs -join ' ') failed (exit $LASTEXITCODE)" }
}

# ---- what is being deployed ----
$branch = (& git -C $repo rev-parse --abbrev-ref HEAD).Trim()
$commit = (& git -C $repo rev-parse --short HEAD).Trim()
Write-Host "Repository : $repo"
Write-Host "Branch     : $branch   commit $commit"
$dirty = & git -C $repo status --porcelain -- backend
if ($dirty) {
    Write-Warning "backend/ has uncommitted changes. They WILL be included in the Space but are not in git:"
    $dirty | ForEach-Object { Write-Host "   $_" }
}
if ($Push) {
    if (-not $SpaceUrl) { throw "-Push needs -SpaceUrl https://huggingface.co/spaces/USER/NAME" }
    if ($branch -ne "main" -and -not $AllowBranch) {
        throw "You are on '$branch', not 'main'. Deploy from main (git checkout main; git pull), or add -AllowBranch if you really mean it."
    }
}

# ---- prepare the output folder ----
if ($SpaceUrl -and -not (Test-Path (Join-Path $Out ".git"))) {
    if ((Test-Path $Out) -and (Get-ChildItem $Out -Force | Select-Object -First 1)) {
        throw "$Out exists, is not empty and is not a git clone. Pick another folder with -Out."
    }
    Write-Host "Cloning the Space into $Out ..."
    & git clone $SpaceUrl $Out
    if ($LASTEXITCODE -ne 0) { throw "git clone failed. Check the Space URL and that you are logged in (username + Write token)." }
}
New-Item -ItemType Directory -Force -Path $Out | Out-Null

# Remove only the files this script manages; never touch .git
foreach ($name in @("app", "Dockerfile", "requirements.txt", "README.md", "space_app.py")) {
    $p = Join-Path $Out $name
    if (Test-Path $p) { Remove-Item -Recurse -Force $p }
}

# ---- copy ----
& robocopy (Join-Path $backend "app") (Join-Path $Out "app") /E /XD __pycache__ /XF *.pyc /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy failed (exit $LASTEXITCODE)" }
$utf8 = New-Object System.Text.UTF8Encoding($false)

if (-not $Gradio) {
    # ---- Docker Space (needs a Hugging Face PRO account) ----
    Copy-Item (Join-Path $backend "requirements.txt") (Join-Path $Out "requirements.txt")
    # Dockerfile: same as the repo's, plus proxy headers so the rate limiter sees each visitor's real address
    $docker = [System.IO.File]::ReadAllText((Join-Path $backend "Dockerfile")) -replace "`r`n", "`n"
    $patched = $docker -replace '"--workers", "1"\]', '"--workers", "1", "--proxy-headers", "--forwarded-allow-ips", "*"]'
    if ($patched -eq $docker) { throw "Could not find the uvicorn CMD line in backend/Dockerfile to add proxy headers. Update this script." }
    [System.IO.File]::WriteAllText((Join-Path $Out "Dockerfile"), $patched, $utf8)
    $readme = @"
---
title: Provenance Backend
colorFrom: blue
colorTo: gray
sdk: docker
app_port: 8000
pinned: false
---

Backend API (FastAPI) of the Digital Asset Provenance project. Built from the main branch, commit $commit.
Health check: /health
"@
} else {
    # ---- Gradio-SDK Space (CPU basic needs PRO; the free tier gives ZeroGPU only): Hugging Face runs space_app.py, which serves the FastAPI app on port 7860 ----
    Copy-Item (Join-Path $PSScriptRoot "space_app.py") (Join-Path $Out "space_app.py")
    # Runtime packages only (no test packages), with CPU-only torch from the PyTorch index instead of the big CUDA build.
    $skip = '^\s*(pytest|pytest-timeout|pytest-asyncio|mongomock-motor|matplotlib|pandas|tabulate|scikit-image)\b'
    $lines = [System.IO.File]::ReadAllLines((Join-Path $backend "requirements.txt")) | Where-Object { $_ -notmatch $skip }
    $req = @("--extra-index-url https://download.pytorch.org/whl/cpu") + $lines
    if (-not ($lines -match '^\s*torchvision')) { $req += "torchvision" }
    [System.IO.File]::WriteAllText((Join-Path $Out "requirements.txt"), (($req -join "`n") + "`n"), $utf8)
    $readme = @"
---
title: Provenance Backend
colorFrom: blue
colorTo: gray
sdk: gradio
sdk_version: 6.33.1
python_version: "3.12"
app_file: space_app.py
pinned: false
---

Backend API (FastAPI) of the Digital Asset Provenance project, run from space_app.py. Built from the main branch, commit $commit.
Health check: /health
"@
}
[System.IO.File]::WriteAllText((Join-Path $Out "README.md"), ($readme -replace "`r`n", "`n"), $utf8)

$files = Get-ChildItem $Out -Recurse -File -Force | Where-Object { $_.FullName -notmatch '\\\.git\\' }
$mb = [math]::Round((($files | Measure-Object Length -Sum).Sum / 1MB), 1)
Write-Host ""
Write-Host "Space folder ready: $Out  ($($files.Count) files, $mb MB)"

if (-not $Push) {
    Write-Host "Nothing was sent anywhere. To deploy, run again with:  -SpaceUrl https://huggingface.co/spaces/USER/NAME -Push"
    exit 0
}

# ---- commit and push ----
Invoke-Git $Out @("add", "-A")
$changes = & git -C $Out status --porcelain
if (-not $changes) { Write-Host "The Space already has exactly this code. Nothing to push."; exit 0 }
Invoke-Git $Out @("commit", "-m", "Deploy backend from main $commit")
Write-Host "Pushing to $SpaceUrl (the Space will rebuild; watch the Logs tab) ..."
Invoke-Git $Out @("push")
Write-Host "Pushed. Build progress: $SpaceUrl  (Logs tab). The first build takes 15-30 minutes."
