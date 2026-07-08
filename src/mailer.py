# -*- coding: utf-8 -*-
"""SMTP ile HTML e-posta gönderimi (Gmail SSL varsayılan)."""
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate
from email.header import Header


def send_email(cfg, subject, html_body):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = str(Header(subject, "utf-8"))
    msg["From"] = cfg.MAIL_FROM
    msg["To"] = ", ".join(cfg.mail_recipients())
    msg["Date"] = formatdate(localtime=True)

    # Basit düz metin alternatifi (HTML açılmazsa)
    plain = "Bu e-posta HTML formatındadır. Lütfen HTML destekli bir istemcide görüntüleyin."
    msg.attach(MIMEText(plain, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    context = ssl.create_default_context()
    if cfg.SMTP_PORT == 465:
        with smtplib.SMTP_SSL(cfg.SMTP_HOST, cfg.SMTP_PORT, context=context, timeout=60) as server:
            server.login(cfg.SMTP_USER, cfg.SMTP_PASS)
            server.sendmail(cfg.MAIL_FROM, cfg.mail_recipients(), msg.as_string())
    else:
        with smtplib.SMTP(cfg.SMTP_HOST, cfg.SMTP_PORT, timeout=60) as server:
            server.ehlo()
            server.starttls(context=context)
            server.login(cfg.SMTP_USER, cfg.SMTP_PASS)
            server.sendmail(cfg.MAIL_FROM, cfg.mail_recipients(), msg.as_string())
