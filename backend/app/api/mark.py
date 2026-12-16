"""Mark ALM (Action Large Language Model) Copilot Router.

Provides an agentic AI assistant powered by local Ollama (qwen2.5:1.5b).
Answers provenance and technical questions and emits structured action payloads
for client-side UI navigation, interactive spotlights, 3D twin modes, and modals.
"""
import json
import logging
import re
import time
from collections import OrderedDict
from typing import Optional, Dict, Any
import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.config import settings
from app.ratelimit import limit_ip

logger = logging.getLogger("uvicorn.error")

router = APIRouter()

# Kept deliberately short: the prompt is re-read on every call, so every token here is latency.
SYSTEM_PROMPT = """You are Mark, the assistant of Provenance, an app that keeps a dated record of original images and checks suspected copies against the owner's own works.
Facts you may use (never invent others): a check aligns the suspect onto the original (SIFT+MAGSAC) and compares pixels; "Evidence" only when aligned pixels agree, otherwise a "Lead" for human review. Sealed test, run once: 151 of 160 real Facebook/WhatsApp copies shown as evidence, original found in 105 of 120 collages, 0 of 2,000 unrelated photos claimed, 6 of 160 near-identical same-scene frames wrongly called evidence (a stated limit), median 4.2 s on a laptop CPU. A certificate proves when a file was registered (hash chain + Bitcoin-anchored OpenTimestamps), not who created it. No legal advice.
Reply with ONE JSON object only: {"reply": "<1-2 short, plain sentences>", "action": "<ACTION>", "target": "<route or null>", "tech": "<tech or null>"}
ACTION is one of: NAVIGATE (target one of /, /how-it-works, /check, /works/new, /dashboard, /dashboard?tab=works, /dashboard?tab=checks), START_TUTORIAL (target register_flow|check_flow|twin_tour), OPEN_SIMULATOR, EXPLODE_PIXELS, EXPLAIN_TECH (tech one of phash|openclip|dinov2|sift|c2pa|anchor), FOCUS_REGISTER, NONE.
Use NONE for questions."""


class MarkChatRequest(BaseModel):
    message: str
    current_path: Optional[str] = "/"
    context: Optional[Dict[str, Any]] = None


class MarkChatResponse(BaseModel):
    reply: str
    action: str = "NONE"
    target: Optional[str] = None
    tech: Optional[str] = None
    source: Optional[str] = None   # "facts" (measured results), "app" (a command), "model" (local LLM) or "fallback"


# Questions about the results and limits get exact, pre-written answers (instant, and never a made-up number).
# Every figure comes from the frozen v2.0.0 results (docs/evaluation/BLIND_RESULTS.md, frontend/src/data/results.json).
FACTS = [
    (r"\b(accura\w*|results?|how good|how well|performance|tested|numbers|reliab\w*|success rate|sealed|blind)\b",
     "On a sealed test, run once on 1,400 checks of photos never used in development: 151 of 160 real Facebook and WhatsApp copies "
     "were shown as pixel evidence, the original was found inside 105 of 120 collages, and none of 2,000 unrelated photos was wrongly claimed. "
     "The limit: 6 of 160 near-identical same-scene frames were wrongly called evidence."),
    (r"\b(near[- ]identical|same scene|burst|capture times?|taken seconds)\b",
     "Two frames shot seconds apart can match pixel for pixel, so a result can look like a copy when it is not. The evidence page shows "
     "both capture times and the gap; metadata can be edited, so it is shown for review and never used to grade."),
    (r"\b(limits?|limitations?|weakness\w*|fails?|failures?|can'?t|cannot|wrong|mistakes?|false (positive|alarm)s?|downsides?)\b",
     "The main limits: pixel agreement cannot tell a copy from a nearly identical frame taken moments apart; heavy blur, print-and-scan, "
     "tiny crops and large AI edits give a lead or nothing; fully regenerated images cannot be linked by pixels at all."),
    (r"\b(privacy|private|who can see|my data|secure|security)\b",
     "A check searches only your own registered works. Uploaded images are private and served through signed links that expire. "
     "My answers come from a model running on this computer; voice input uses your browser's speech service."),
    (r"\b(certificate|authorship|ownership|legal|court|copyright law|lawsuit)\b",
     "A certificate proves when the file was registered: a hash chain plus a Bitcoin-anchored OpenTimestamps proof anyone can verify. "
     "It does not prove who created the work, and it is not legal advice."),
    (r"\b(evidence|lead|grades?|proof|prove|what does (a|the) (result|check) mean)\b",
     "Evidence means the aligned pixels agree with your original in the unchanged regions, shown with an overlay, a heat-map and the changed "
     "regions. A lead means the images align but the pixels differ, so a person must review it. A similar image without alignment is only a search signal."),
    (r"\b(ai[- ]edit\w*|ai[- ]generated|generative|deepfakes?|midjourney|stable diffusion|gemini)\b",
     "Light AI edits usually still give evidence for the unchanged regions; larger edits give a lead; fully regenerated images cannot be "
     "linked by pixels. Declared AI metadata (C2PA, IPTC) is shown when the file carries it."),
    (r"\b(how (long|fast)|speed|latency|slow)\b",
     "About 4 seconds per check (median 4.2 s) on a laptop CPU; most of the time goes into aligning the images."),
    (r"\b(baselines?|compared?|comparison|sscd|pdq|better than|other tools?)\b",
     "On the same sealed checks, pHash, PDQ, CLIP, DINOv2 and SSCD found none of the works hidden inside collages, and none of them can "
     "show pixel-level proof. They are much faster (milliseconds); the gate takes seconds but shows why with images."),
    (r"\b(memes?|collages?|picture[- ]in[- ]picture|screenshots?|crop\w*|whatsapp|facebook|instagram|repost\w*)\b",
     "Yes, within limits. On the sealed test the original was found inside 105 of 120 collages and picture-in-picture copies, and 151 of 160 real "
     "Facebook and WhatsApp copies were shown as pixel evidence. Very small crops and heavy edits may only give a lead."),
    (r"\b(reverse image|google (lens|images)|tineye|search the (web|internet)|online search)\b",
     "A reverse image search finds similar pictures on the web. Provenance answers a narrower question for your own registered works: does this "
     "suspect derive from your original, with pixel-level proof and a dated record. It does not search the web."),
    (r"\b(how does (it|this|provenance|the (app|system|check)) work|pipeline|steps?|under the hood)\b",
     "Register an original to fingerprint it and timestamp it. To check a copy, we find your works that look like it, align the copy onto the "
     "original with SIFT and MAGSAC, compare the pixels, and grade the result: evidence only when the aligned pixels agree, otherwise a lead."),
    (r"\b(team|who (made|built|created) (this|it|you)|about (the )?project|mentor|students?)\b",
     "Provenance was built by Aayush Malhotra, Vivek Maheshwari and Manav Lathiya, mentored by Prof. Pinal M. Hansora."),
    (r"\b(version|v2|v1\.3|which config\w*)\b",
     "The deployed gate is v2.0.0. The pre-registered rule picked v1.3.0; v2.0.0 was chosen afterwards, by judgement, because it finds far "
     "more collages and makes fewer wrong-work proofs, at about 6 points less evidence on single edits."),
    (r"\b(what (is|does) (this|provenance|the app)|what can you do|who are you|help)\b",
     "Provenance keeps a dated record of your original images and checks suspected copies against them, with evidence you can inspect. "
     "Ask me about the results or limits, or tell me to register a work, check a copy or open the tutorial."),
]


def _facts_answer(message: str) -> Optional[MarkChatResponse]:
    msg = message.lower()
    for pattern, reply in FACTS:
        if re.search(pattern, msg):
            return MarkChatResponse(reply=reply, action="NONE", source="facts")
    return None


def _fallback_intent_matcher(message: str, current_path: str = "/") -> MarkChatResponse:
    """Deterministic fallback matcher if Ollama is warming up, downloading, or unreachable."""
    msg = message.lower().strip()

    # Explode pixels / 3D twin simulator
    if any(k in msg for k in ["explode", "pixels", "pixel explode", "3d explode"]):
        return MarkChatResponse(
            reply="Opening the tutorial film: watch the photo shrink to 32 by 32 pixels and become a 64-bit perceptual hash.",
            action="EXPLODE_PIXELS",
            target="/how-it-works",
        )

    # Tech explanations
    if "phash" in msg or "perceptual hash" in msg:
        return MarkChatResponse(
            reply="pHash is a 64-bit fingerprint of an image coarse structure. It tolerates recompression and mild resizing, but not crops or flips.",
            action="EXPLAIN_TECH",
            tech="phash",
            target="/how-it-works",
        )
    if "openclip" in msg or "clip" in msg or "semantic" in msg:
        return MarkChatResponse(
            reply="OpenCLIP turns an image into 512 numbers describing its content, so similar pictures end up close together. We use it to find candidate originals.",
            action="EXPLAIN_TECH",
            tech="openclip",
            target="/how-it-works",
        )
    if "dino" in msg or "dinov2" in msg:
        return MarkChatResponse(
            reply="DINOv2 vectors capture visual structure. We also store five crop vectors per work so cropped copies can be found.",
            action="EXPLAIN_TECH",
            tech="dinov2",
            target="/how-it-works",
        )
    if "sift" in msg or "magsac" in msg or "homography" in msg:
        return MarkChatResponse(
            reply="SIFT finds distinctive points in both images and MAGSAC fits a 3 by 3 transform, which tells us whether one image is a cropped, rotated or mirrored version of the other.",
            action="EXPLAIN_TECH",
            tech="sift",
            target="/how-it-works",
        )
    if "c2pa" in msg or "credential" in msg:
        return MarkChatResponse(
            reply="C2PA is signed metadata about how a file was made. We read it when it is present, but many platforms strip it, so its absence means nothing.",
            action="EXPLAIN_TECH",
            tech="c2pa",
            target="/how-it-works",
        )
    if "bitcoin" in msg or "anchor" in msg or "opentimestamp" in msg or "ots" in msg or "blockchain" in msg:
        return MarkChatResponse(
            reply="OpenTimestamps sends your record hash to public calendar servers, which later commit it to Bitcoin, so the record can be shown to have existed by that time.",
            action="EXPLAIN_TECH",
            tech="anchor",
            target="/how-it-works",
        )

    # Register original work
    if re.search(r"\b(register\w*|upload|protect my work|new work)\b", msg):
        return MarkChatResponse(
            reply="Taking you to registration. Upload your original to get a certificate with its fingerprints and timestamp.",
            action="FOCUS_REGISTER",
            target="/works/new",
        )

    # Infringement check
    if re.search(r"\b(check|infring\w*|scan|stolen|copied|inspect)\b", msg):
        return MarkChatResponse(
            reply="Opening the copy check. Upload the suspect image: we compare it only with your own works and show graded evidence.",
            action="NAVIGATE",
            target="/check",
        )

    # How it works / 3D twin
    if re.search(r"\b(tutorial|how it works|twin|simulator|3d|film|video)\b", msg):
        return MarkChatResponse(
            reply="Opening the tutorial. Watch the 90-second film, or step through each stage; the numbers on those cards are examples.",
            action="OPEN_SIMULATOR",
            target="/how-it-works",
        )

    # Tutorial / Onboarding
    if re.search(r"\b(guided tour|tour|guide me|walk me through|onboard\w*)\b", msg):
        return MarkChatResponse(
            reply="Starting a short guided tour of registration. Follow the highlight and press Next.",
            action="START_TUTORIAL",
            target="register_flow",
        )

    # Dashboard / My Works
    if any(k in msg for k in ["my work", "dashboard", "certificates", "portfolio"]):
        return MarkChatResponse(
            reply="Opening your registered works, where you can download certificates.",
            action="NAVIGATE",
            target="/dashboard?tab=works",
        )

    # Gallery / works
    if re.search(r"\b(gallery|showcase|explore)\b", msg):
        return MarkChatResponse(reply="Opening your registered works.", action="NAVIGATE", target="/dashboard?tab=works")

    # Default general reply
    return MarkChatResponse(
        reply="I can explain the results and limits, or take you somewhere: try 'how accurate is it?', 'check a copy' or 'open the tutorial'.",
        action="NONE",
    )


ALLOWED_ROUTES = {"/", "/how-it-works", "/check", "/works/new", "/dashboard", "/dashboard?tab=works", "/dashboard?tab=checks"}
ALLOWED_TECH = {"phash", "openclip", "dinov2", "sift", "c2pa", "anchor"}
ALLOWED_TOURS = {"register_flow", "check_flow", "twin_tour"}


def sanitize(res: "MarkChatResponse") -> "MarkChatResponse":
    """Whatever the model returns, only whitelisted actions with whitelisted targets reach the client."""
    action, target, tech = res.action, res.target, res.tech
    if action == "NAVIGATE" and target not in ALLOWED_ROUTES:
        action, target = "NONE", None
    if action == "EXPLAIN_TECH" and tech not in ALLOWED_TECH:
        action, tech = "NONE", None
    if action == "START_TUTORIAL" and target not in ALLOWED_TOURS:
        target = "register_flow"
    if action not in ("NAVIGATE", "START_TUTORIAL"):
        target = target if target in ALLOWED_ROUTES else None
    if action != "EXPLAIN_TECH":
        tech = None
    return MarkChatResponse(reply=res.reply[:400], action=action, target=target, tech=tech, source=res.source)


VALID_ACTIONS = {"NAVIGATE", "START_TUTORIAL", "OPEN_SIMULATOR", "EXPLODE_PIXELS", "EXPLAIN_TECH", "FOCUS_REGISTER", "NONE"}
KEEP_ALIVE = "60m"          # keep the model resident; the default 5 min unloads it and costs a cold start
LLM_OPTIONS = {"temperature": 0, "num_predict": 110, "num_ctx": 1536}

_client: Optional[httpx.AsyncClient] = None
_cache: "OrderedDict[tuple, MarkChatResponse]" = OrderedDict()


def _http() -> httpx.AsyncClient:
    """One pooled client: opening a new connection per question added measurable delay."""
    global _client
    if _client is None:
        _client = httpx.AsyncClient(base_url=settings.OLLAMA_HOST.rstrip("/"), timeout=httpx.Timeout(4.5, connect=0.5))
    return _client


def _is_question(message: str) -> bool:
    m = message.strip().lower()
    return m.endswith("?") or bool(re.match(r"(what|how|why|is|are|does|do|can|could|will|would|when|who|where|which|tell me)\b", m))


def _rule_intent(message: str, current_path: str) -> Optional[MarkChatResponse]:
    """Instant answer for the clear commands the app supports; None means 'open-ended, ask the model'."""
    res = _fallback_intent_matcher(message, current_path)
    return None if res.action == "NONE" else res


_model_down_until = 0.0
MODEL_RETRY_SECONDS = 60


async def query_ollama(message: str, current_path: str = "/") -> Optional[MarkChatResponse]:
    """Ask the local model for an open-ended question, with JSON-constrained output.
    After a failure the model is skipped for a minute, so replies stay instant while it is unavailable."""
    global _model_down_until
    if time.monotonic() < _model_down_until:
        return None
    try:
        resp = await _http().post("/api/chat", json={
            "model": settings.OLLAMA_MODEL,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                         {"role": "user", "content": f"[page {current_path}] {message}"}],
            "format": "json", "stream": False, "keep_alive": KEEP_ALIVE, "options": LLM_OPTIONS,
        })
        if resp.status_code != 200:
            return None
        content = resp.json().get("message", {}).get("content", "").strip()
        content = re.sub(r"^```(?:json)?\s*", "", content)
        content = re.sub(r"\s*```$", "", content)
        parsed = json.loads(content)
        action = str(parsed.get("action", "NONE")).upper()
        if action not in VALID_ACTIONS:
            action = "NONE"
        return sanitize(MarkChatResponse(reply=str(parsed.get("reply", "")).strip() or "I've processed your request.",
                                         action=action, target=parsed.get("target"), tech=parsed.get("tech"), source="model"))
    except Exception as exc:
        logger.warning("Ollama call failed or timed out (%s). Using deterministic fallback matcher.", exc)
    _model_down_until = time.monotonic() + MODEL_RETRY_SECONDS
    return None


async def warm_up() -> None:
    """Load the model into memory and prime the prompt cache so the first real question is fast."""
    try:
        await _http().post("/api/chat", json={
            "model": settings.OLLAMA_MODEL,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": "[page /] hello"}],
            "format": "json", "stream": False, "keep_alive": KEEP_ALIVE, "options": {**LLM_OPTIONS, "num_predict": 8},
        }, timeout=60.0)
        logger.info("Mark model %s warmed up.", settings.OLLAMA_MODEL)
    except Exception as exc:
        logger.info("Mark warm-up skipped (%s).", exc)


@router.post("/chat", response_model=MarkChatResponse, dependencies=[Depends(limit_ip("mark", 30, 60))])
async def mark_chat(req: MarkChatRequest):
    """Clear commands answer instantly from rules; open questions go to the local model, with rules as the safety net."""
    path = req.current_path or "/"
    key = (re.sub(r"\s+", " ", req.message.lower().strip()), path)
    if key in _cache:
        _cache.move_to_end(key)
        return _cache[key]
    res = _facts_answer(req.message) if _is_question(req.message) else None
    if res is None and (res := _rule_intent(req.message, path)) is not None:
        res = res.model_copy(update={"source": "app"})
    res = res or _facts_answer(req.message)
    if res is None:
        res = await query_ollama(req.message, path)
    if res is None:
        res = _fallback_intent_matcher(req.message, path).model_copy(update={"source": "fallback"})
    _cache[key] = res
    if len(_cache) > 128:
        _cache.popitem(last=False)
    return res
