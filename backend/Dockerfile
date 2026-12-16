# Backend image: FastAPI + the gate pipeline on CPU. Model weights are baked into the image at build time so a cold start does
# not download anything (needs internet during `docker build`, about 1.5 GB of layers in total).
FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 HF_HOME=/opt/models/hf TORCH_HOME=/opt/models/torch \
    GATE_CONFIG=config_v2_1.yaml UPLOAD_DIR=/data/uploads

WORKDIR /app

# CPU-only torch first (the default Linux wheel pulls CUDA libraries that are gigabytes and unused here)
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app ./app

# Bake the three embedding models (CLIP ViT-B/32 laion2b, DINOv2-small) into the image
RUN python -c "from app.fingerprint.embedding import get_model; get_model(); \
from app.gate.retrieve import get_clip_model, get_dino_model; get_clip_model(); get_dino_model()"

RUN useradd --create-home app && mkdir -p /data/uploads && chown -R app /data /app
USER app
VOLUME /data

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

# ONE worker on purpose: the models are loaded once (about 1.5 GB of memory) and running jobs are held in the process.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
