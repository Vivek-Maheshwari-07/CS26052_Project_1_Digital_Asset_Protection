"""Entry point of the Hugging Face Space (Gradio SDK Space, free CPU tier).

Docker Spaces are a paid feature on some accounts, so the backend runs as a plain Python Space instead: Hugging Face starts this file
(app_file in the Space README), and it serves the FastAPI app on port 7860, the port Spaces expose. No Gradio code is used.
Settings come from the Space's secrets; the two below are the values the Dockerfile sets in the image.
"""
import os

os.environ.setdefault("GATE_CONFIG", "config_v2_1.yaml")        # gate v2.1.0 (same as backend/Dockerfile)
os.environ.setdefault("UPLOAD_DIR", "/tmp/uploads")             # the Space disk is temporary; images are lost on restart

import uvicorn  # noqa: E402

if __name__ == "__main__":
    # ONE worker on purpose (the models load once, running jobs live in the process); proxy headers so the rate limiter
    # sees each visitor's real address instead of the Hugging Face proxy's.
    uvicorn.run("app.main:app", host="0.0.0.0", port=int(os.environ.get("PORT", "7860")), workers=1,
                proxy_headers=True, forwarded_allow_ips="*")
