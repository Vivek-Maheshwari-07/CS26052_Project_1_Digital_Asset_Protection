from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB: str = "digital_asset"

    # Auth / JWT
    JWT_SECRET: str = "change-me-in-backend-.env"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # One-time passwords
    OTP_LENGTH: int = 6
    OTP_EXPIRE_MINUTES: int = 10
    OTP_MAX_ATTEMPTS: int = 5
    OTP_RESEND_COOLDOWN_SECONDS: int = 60
    OTP_MAX_SENDS: int = 5

    # Request rate limits (in-memory, per process; see app/ratelimit.py). Turn off only in tests.
    RATE_LIMIT_ENABLED: bool = True

    # Login lockout
    LOGIN_MAX_FAILURES: int = 5
    LOGIN_LOCKOUT_MINUTES: int = 15

    # SMTP (Gmail App Password, Brevo, Outlook, ...). If SMTP_HOST is empty,
    # emails are printed to the backend console instead of being sent.
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_USE_SSL: bool = False  # True for port 465, False for STARTTLS on 587
    EMAIL_FROM: str = ""
    EMAIL_FROM_NAME: str = "Provenance"
    # Local demos without SMTP: return the sign-up code to the browser so the page can show it.
    # Only for sign-up codes (never password resets) and only while SMTP_HOST is empty.
    DEV_SHOW_OTP: bool = False

    FRONTEND_ORIGIN: str = "http://localhost:5173"
    PUBLIC_BASE_URL: str = "http://localhost:8000"

    # Image storage (local folder; swap app/storage.py for S3/Cloudinary later)
    UPLOAD_DIR: str = ""  # default: backend/uploads
    # Images are private: the API hands out signed links that expire (HMAC over path + expiry, keyed by JWT_SECRET).
    MEDIA_URL_TTL_SECONDS: int = 6 * 3600

    # Score fusion: confidence = sigmoid(W_EMB * embedding + W_PHASH * phash + BIAS).
    # Fitted by eval/evaluate.py (run 20261004-061543: 40 photos x 21 edits, 5-fold CV);
    # rerun it on your own test set and paste its output here or in .env.
    FUSION_W_EMBEDDING: float = 27.887
    FUSION_W_PHASH: float = 13.085
    FUSION_BIAS: float = -25.773
    # Verdict thresholds on that confidence: 0.1% and 1% false-positive rate on the eval set
    MATCH_LIKELY: float = 0.996
    MATCH_POSSIBLE: float = 0.27
    # A new registration is refused as a duplicate if it is this close to an existing work
    DUPLICATE_EMBEDDING: float = 0.95
    DUPLICATE_PHASH: float = 0.9
    # ...but a perceptual-hash match alone is not enough: 64 bits of low-frequency layout cannot tell two product shots on the
    # same backdrop apart (audit: lookalike pHash 0.94 with embedding 0.76). A pHash-only duplicate also needs this embedding score.
    DUPLICATE_PHASH_MIN_EMBEDDING: float = 0.80

    # What registration does with an upload whose own metadata (signed C2PA manifest or IPTC DigitalSourceType) declares it
    # AI-generated. "block": refuse it, unless the creator confirms (then it is registered and labelled AI-generated);
    # "label": register it and label it; "off": ignore the declaration. This reads only what the file says about itself:
    # metadata removed by a screenshot, a re-save or a chat app is invisible to it (no pixel-level AI detector ships; see
    # docs/GATE_AUDIT.md).
    AI_DECLARED_POLICY: str = "block"

    # Folder of sample images shown in the dashboard Discover feed (default: <repo>/dataset/distractors)
    SHOWCASE_DIR: str = ""

    # Geometric verification gate (app/gate): SIFT+MAGSAC alignment, dense evidence, tiered verdicts.
    # Needs the DINOv2/CLIP weights; set False to run with the fingerprint scores only.
    GATE_ENABLED: bool = True

    # OpenTimestamps anchoring of registry hashes (Bitcoin-backed, free)
    OTS_ENABLED: bool = True
    OTS_CALENDARS: str = "https://a.pool.opentimestamps.org,https://b.pool.opentimestamps.org"

    # Booth mode (exhibitions / viva demo): walk-up visitors get a guest session with no sign-up, and their
    # checks search the works registered by BOOTH_GALLERY_USERNAME. See app/api/booth.py.
    BOOTH_MODE: bool = False
    BOOTH_GALLERY_USERNAME: str = ""
    # Comma-separated usernames whose registered works join the booth gallery (they are searched by
    # visitors' checks and offered as "the work you copied"), in addition to BOOTH_GALLERY_USERNAME's.
    BOOTH_EXTRA_USERNAMES: str = ""
    # Address the QR code points phones at. Empty = detect the laptop's Wi-Fi address automatically.
    BOOTH_HOST: str = ""

    # Mark local ALM Copilot (Ollama)
    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:1.5b"

    @property
    def email_enabled(self) -> bool:
        return bool(self.SMTP_HOST)


settings = Settings()
