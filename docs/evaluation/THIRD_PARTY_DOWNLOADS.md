# Third-party downloads (what, where from, how verified)

Every download made for this project after 25 Oct 2026 is listed here with its source and checksum. All downloads need the user's
explicit yes first; sizes are checked before downloading (disk budget: about 20 GB free).

## SSCD model weights (Day 4, 26 Oct 2026)

| item | value |
|---|---|
| file | `sscd_disc_mixup.torchscript.pt` (ResNet50 trunk, 512-d descriptor, trained on DISC with advanced augmentations and mixup) |
| saved as | `backend/models/sscd_disc_mixup.torchscript.pt` (ignored by git) |
| source | https://dl.fbaipublicfiles.com/sscd-copy-detection/sscd_disc_mixup.torchscript.pt (the link listed in the README of https://github.com/facebookresearch/sscd-copy-detection, Meta's official repository) |
| paper | Pizzi et al., "A Self-Supervised Descriptor for Image Copy Detection", CVPR 2022 (arXiv 2202.10261) |
| size | 98,791,638 bytes (equals the server's Content-Length) |
| SHA-256 | `9f26bd4c848cc19b73d2ae92eea6e04886f61a7b764ceb7a13aeee62e6a6db56` |
| published checksum | none (the README does not publish one), so this hash is our own record of the file we used; HTTPS transport; the server's Last-Modified is 25 Mar 2022 |
| licence | MIT for the SSCD code (the README); the weights are distributed from the same repository |
| use | baseline copy-detection descriptor in `backend/eval/baselines_eval.py`; later possibly as the retrieval stage |
| note | loaded with `torch.jit.load`. TorchScript archives can contain code, so only load files from a source you trust; this one comes from Meta's official host. PyTorch reports `torch.jit.load` as deprecated; it still works on the installed version. |

## pdqhash 0.2.8 (Day 4, 26 Oct 2026)

| item | value |
|---|---|
| package | `pdqhash==0.2.8`, Python bindings for Meta's PDQ perceptual hash (third-party binding by Fausto Morales; the algorithm is Meta's) |
| source | PyPI, wheel `pdqhash-0.2.8-cp313-cp313-win_amd64.whl`, home page https://github.com/faustomorales/pdqhash-python |
| size | 42,643 bytes |
| SHA-256 | `b3f892a767708eb63a7b3498e23582a34890a0f2a31833d28fd16c355e1f0d4d` |
| cross-check | equals the digest PyPI publishes for that file |
| licence | MIT |
| install | `pip install --no-deps pdqhash==0.2.8` (no dependencies were pulled in; OpenCV was not touched) |
| use | PDQ baseline in `backend/eval/baselines_eval.py`; listed in `backend/requirements.txt` as an evaluation-only dependency |

## COCO val2017 images, used as extra negatives (Day 6, 26 Oct 2026)

| item | value |
|---|---|
| file | `val2017.zip` (5,000 everyday photographs, mostly 640 px on the long side) |
| source | http://images.cocodataset.org/zips/val2017.zip (the link on https://cocodataset.org/#download; plain HTTP, the host did not answer over HTTPS) |
| size | 815,585,330 bytes (equals the server's Content-Length) |
| SHA-256 | `4f7e2ccb2866ec5041993c9cf2a952bbed69647b115d0f74da7ce8f4bef82f05` (our own record; COCO publishes no checksum) |
| integrity | every member's CRC checked (all 5,000 passed). Authenticity is not proven: the transfer was over HTTP. The worst case is a damaged or odd image, not code: only the images were read, with Pillow, by a standalone script run with `python -I` in a new folder |
| licence | images come from Flickr under their own licences (https://cocodataset.org/#termsofuse); evaluation use only, not redistributed, not committed (`dataset_negatives/` is git-ignored) |
| what was kept | 2,000 images drawn with a fixed seed (20261026), written byte for byte to `dataset_negatives/images/` (315 MB); 7 skipped as under 200 px on a side; the archive was deleted afterwards |
| record | `dataset_negatives/manifest.csv` (relation `unrelated`, split `test`) and `dataset_negatives/source.json` |
| use | extra negatives for the baseline comparison and for the gate's false-evidence bound (Days 6 and 7). They are an easier and different population than the dataset (everyday photos, not art, logos or documents), so results on them show behaviour on unrelated photos only |

## Still to be requested (each needs a fresh yes with the size first)

Copydays (size to be checked, Day 12), Pinterest labelled pairs (size to be checked, optional),
LightGlue/DISK weights (Day 20).

## VISION subset (Day 8, 28 Oct 2026)
- Source: https://lesc.dinfo.unifi.it/VISION/ (Univ. of Florence). Licence CC BY-SA 4.0; cite Shullani et al., "VISION: a video and image dataset for source identification", EURASIP J. Info. Security 2017. Not redistributed (git-ignored).
- What: first 40 photos of devices D02 iPhone 4s, D03 Huawei P9, D06 iPhone 6, each in four versions: `nat` (native), `natFBH` (Facebook high), `natFBL` (Facebook low), `natWA` (WhatsApp). 480 JPEGs, 500.3 MB, in `dataset_external/vision/`. Pair by number.
- Checksums: `dataset_external/vision/SHA256_manifest.csv` (480 rows). Platform processing dates from 2017.

## Copydays (Day 8, 28 Oct 2026)
- Source: INRIA Copydays (Jegou, Douze, Schmid, ECCV 2008). The INRIA host (pascal.inrialpes.fr) was unreachable, so the archives came from Meta's copy `https://dl.fbaipublicfiles.com/vissl/datasets/` (same names as the INRIA ones). INRIA holds the copyright; research use; not redistributed (git-ignored).
- `copydays_original.tar.gz`: 217,895,397 bytes, SHA-256 8b85b7914fd0145bc258bde3440f6a622243ca91ee085fe2025ce7bdeb0bfb8e; 157 files, 209 MB extracted.
- `copydays_strong.tar.gz`: 62,884,651 bytes, SHA-256 7852c64aa4a37e8329ce08159fc947c16f09c66737db0a2479a90fc9ae40760c; 229 files, 60.4 MB extracted.
- Extracted with a member check (no unsafe paths or non-regular members); archives deleted afterwards. Folder: `dataset_external/copydays/`.

## MagicBrush dev shard (Day 9, 28 Oct 2026)
- Source: https://huggingface.co/datasets/osunlp/MagicBrush , file `data/dev-00000-of-00004-f147d414270a90e1.parquet`. Licence CC BY 4.0; cite Zhang et al., "MagicBrush: A Manually Annotated Dataset for Instruction-Guided Image Editing", NeurIPS 2023. Photographs are COCO images resized to 512 px.
- Size 386,604,794 bytes, SHA-256 db6789cd858412dec664f9834a6309e9f998bcc827ac70d3f78252da10be4f97 (also in `dataset_external/magicbrush/_download.log`).
- Used only for the turn-1 pairs (72 original and AI-edited images) extracted by `backend/eval/make_magicbrush_set.py` into `dataset_external/magicbrush_set/`; the parquet file was deleted after extraction.
- Reading it needed `pyarrow` 26.0.0 (PyPI, installed into a scratch folder, not into the project environment).

## VISION extra phones (flaw survey, 1 Nov 2026)
- Source: https://lesc.dinfo.unifi.it/VISION/ (CC BY-SA 4.0; cite Shullani et al., EURASIP J. Info. Security 2017). Not redistributed (`dataset_external/` is git-ignored).
- What: the first 70 native photos (`nat/`) of D05 Apple iPhone 5c, D09 Apple iPhone 4 and D19 Apple iPhone 6 Plus, 210 JPEGs, about 385 MB, in `dataset_external/vision_extra/`. Purpose: more same-device, same-scene shots to size flaw F1 (false evidence between similar photographs). Approved by the user; size measured before downloading (first 40 per phone: 219.5 MB, extended to 70 each within the approved ~400 MB).
- Checksums: `dataset_external/vision_extra/SHA256_manifest.csv` (one row per file).

## VISION blind-set photos (2 Nov 2026)
- Source: https://lesc.dinfo.unifi.it/VISION/ (CC BY-SA 4.0; cite Shullani et al., EURASIP J. Info. Security 2017). Not redistributed (`dataset_external/` is git-ignored).
- What: for four phones that no earlier test used (D15 Apple iPhone 6, D28 Huawei P8, D31 Samsung Galaxy S4 Mini, D27 Samsung Galaxy S5): the first 40 native photos (`nat/`) and, for the first 20 of each, the real Facebook-low (`natFBL/`) and WhatsApp (`natWA/`) copies: 320 JPEGs, 487.0 MB, in `dataset_external/vision_blind/`. Approved by the user ("go for the vision dataset"; the script computed the exact size first and refused to download above 495 MB).
- Purpose: the **sealed blind set** for the frozen v2 pipeline. These files are not to be used for development, tuning or looking at results until the frozen final run; edits are generated from fixed seeds and not run.
- Checksums: `dataset_external/vision_blind/SHA256_manifest.csv`.
