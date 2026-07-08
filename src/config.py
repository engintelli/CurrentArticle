# -*- coding: utf-8 -*-
"""Ortam değişkenlerini ve çalışma ayarlarını yükler."""
import os


def _get(name, default=None):
    v = os.environ.get(name)
    return v if v not in (None, "") else default


class Config:
    # --- Tarama penceresi ---
    # Son kaç günün makaleleri taransın (PubMed'e eklenme tarihine göre).
    LOOKBACK_DAYS = int(_get("LOOKBACK_DAYS", "7"))
    # Her alt dalda en fazla kaç makale gösterilsin (öz seçki).
    MAX_PER_SUBSPECIALTY = int(_get("MAX_PER_SUBSPECIALTY", "3"))
    # Özet mail'de kaç karaktere kısaltılsın (0 = kısaltma yok, tam abstract).
    ABSTRACT_MAXLEN = int(_get("ABSTRACT_MAXLEN", "0"))

    # --- NCBI E-utilities ---
    # Opsiyonel ama önerilir: NCBI API anahtarı hız limitini 3/s -> 10/s yapar.
    NCBI_API_KEY = _get("NCBI_API_KEY")
    # NCBI görgü kuralı: tool + e-posta gönder.
    NCBI_TOOL = _get("NCBI_TOOL", "urology-radar")
    NCBI_EMAIL = _get("NCBI_EMAIL", _get("MAIL_TO", "unknown@example.com"))

    # --- Teslim yöntemi ---
    # "pages"        = GitHub Pages web sitesi (link'i aç, hep güncel) — PAROLASIZ
    # "github_issue" = GitHub bildirimi ile mail — parolasız
    # "resend"       = gerçek e-posta, sadece API anahtarı
    # "smtp"         = klasik SMTP
    DELIVERY = _get("DELIVERY", "pages").lower()

    # pages yöntemi çıktısının yazılacağı klasör
    SITE_DIR = _get("SITE_DIR", "site")

    # --- github_issue yöntemi ---
    # GITHUB_TOKEN ve GITHUB_REPOSITORY Actions içinde otomatik gelir; elle girmezsin.
    GITHUB_TOKEN = _get("GITHUB_TOKEN")
    GITHUB_REPOSITORY = _get("GITHUB_REPOSITORY")   # "kullanici/repo"
    # Issue'yu sana atayıp e-posta bildirimi tetikler. GitHub kullanıcı adın.
    GH_ASSIGNEE = _get("GH_ASSIGNEE")

    # --- resend yöntemi ---
    RESEND_API_KEY = _get("RESEND_API_KEY")
    RESEND_FROM = _get("RESEND_FROM", "onboarding@resend.dev")

    # --- E-posta (SMTP) ---
    SMTP_HOST = _get("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(_get("SMTP_PORT", "465"))
    SMTP_USER = _get("SMTP_USER")            # gönderen e-posta
    SMTP_PASS = _get("SMTP_PASS")            # Gmail "uygulama şifresi"
    MAIL_FROM = _get("MAIL_FROM", _get("SMTP_USER"))
    MAIL_TO = _get("MAIL_TO")                # alıcı(lar), virgülle ayır
    MAIL_SUBJECT_PREFIX = _get("MAIL_SUBJECT_PREFIX", "Üroloji Radar")

    # --- Davranış ---
    # E-posta göndermeyi kapat, sadece HTML dosyası üret (yerel test için).
    DRY_RUN = _get("DRY_RUN", "false").lower() in ("1", "true", "yes")

    @classmethod
    def mail_recipients(cls):
        if not cls.MAIL_TO:
            return []
        return [x.strip() for x in cls.MAIL_TO.split(",") if x.strip()]

    @classmethod
    def validate_for_send(cls):
        missing = []
        if cls.DELIVERY == "pages":
            pass  # hiçbir secret gerekmez
        elif cls.DELIVERY == "github_issue":
            if not cls.GITHUB_TOKEN:
                missing.append("GITHUB_TOKEN (Actions içinde otomatik gelir)")
            if not cls.GITHUB_REPOSITORY:
                missing.append("GITHUB_REPOSITORY (Actions içinde otomatik gelir)")
        elif cls.DELIVERY == "resend":
            if not cls.RESEND_API_KEY:
                missing.append("RESEND_API_KEY")
            if not cls.mail_recipients():
                missing.append("MAIL_TO")
        elif cls.DELIVERY == "smtp":
            if not cls.SMTP_USER:
                missing.append("SMTP_USER")
            if not cls.SMTP_PASS:
                missing.append("SMTP_PASS")
            if not cls.mail_recipients():
                missing.append("MAIL_TO")
        else:
            missing.append(f"bilinmeyen DELIVERY='{cls.DELIVERY}'")
        return missing
