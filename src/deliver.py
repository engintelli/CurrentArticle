# -*- coding: utf-8 -*-
"""
Parolasız / API-anahtarlı teslim yöntemleri.

  github_issue : Her hafta repoda bir Issue açar. GitHub, issue'yu sana
                 atadığında (assignee) otomatik e-posta bildirimi gönderir.
                 Hiçbir e-posta parolası gerekmez; kullanılan GITHUB_TOKEN
                 Actions içinde otomatik üretilir, sen görmezsin bile.

  resend       : Resend API ile gerçek HTML e-posta gönderir. Yalnızca bir API
                 anahtarı kullanır (posta kutusu parolan DEĞİL). Anahtar sızsa
                 bile Google hesabına erişim vermez.
"""
import json
import requests


def deliver_github_issue(cfg, title, markdown_body):
    repo = cfg.GITHUB_REPOSITORY
    url = f"https://api.github.com/repos/{repo}/issues"
    headers = {
        "Authorization": f"Bearer {cfg.GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    payload = {"title": title, "body": markdown_body, "labels": ["uroloji-radar"]}
    if cfg.GH_ASSIGNEE:
        payload["assignees"] = [cfg.GH_ASSIGNEE]

    r = requests.post(url, headers=headers, data=json.dumps(payload), timeout=45)
    if r.status_code == 201:
        data = r.json()
        return f"Issue açıldı: {data.get('html_url', '')}"
    # assignee geçersizse (ör. yanlış kullanıcı adı) etiketsiz/atamasız tekrar dene
    if r.status_code in (404, 422) and cfg.GH_ASSIGNEE:
        payload.pop("assignees", None)
        r2 = requests.post(url, headers=headers, data=json.dumps(payload), timeout=45)
        if r2.status_code == 201:
            return ("Issue açıldı (assignee atlanamadı — GH_ASSIGNEE kullanıcı adını "
                    "kontrol et): " + r2.json().get("html_url", ""))
    raise RuntimeError(f"GitHub issue oluşturulamadı: HTTP {r.status_code} — {r.text[:300]}")


def deliver_resend(cfg, subject, html_body):
    url = "https://api.resend.com/emails"
    headers = {
        "Authorization": f"Bearer {cfg.RESEND_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "from": cfg.RESEND_FROM,
        "to": cfg.mail_recipients(),
        "subject": subject,
        "html": html_body,
    }
    r = requests.post(url, headers=headers, data=json.dumps(payload), timeout=45)
    if r.status_code in (200, 201):
        return f"Resend ile gönderildi: {', '.join(cfg.mail_recipients())}"
    raise RuntimeError(f"Resend gönderimi başarısız: HTTP {r.status_code} — {r.text[:300]}")
