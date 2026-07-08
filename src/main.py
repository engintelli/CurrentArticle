# -*- coding: utf-8 -*-
"""
Üroloji Radar — ana çalıştırma.

  python src/main.py

Adımlar: dergileri tara -> makaleleri çek -> sınıflandır -> skorla -> öz seçki ->
HTML üret -> e-posta gönder (DRY_RUN=false ise).
"""
import os
import sys
import traceback
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "config"))

from config import Config                      # noqa: E402
from journals import JOURNALS, QUARTILE_SOURCE  # noqa: E402
import fetch                                    # noqa: E402
import classify                                 # noqa: E402
import render                                   # noqa: E402
import mailer                                   # noqa: E402
import deliver                                  # noqa: E402


def collect_articles(cfg):
    all_articles = []
    flagship_names = set()
    scanned = 0

    for j in JOURNALS:
        name = j["name"]
        # Flagship = Q1 ve genel (default_subspecialty None) dergiler + EU ailesi
        if j["quartile"].upper() == "Q1" and j.get("default_subspecialty") is None:
            flagship_names.add(name)
        try:
            pmids = fetch.esearch_pmids(cfg, j["issn"])
        except Exception as e:  # noqa: BLE001
            print(f"  ! {name}: esearch hatası: {e}", file=sys.stderr)
            continue
        scanned += 1
        if not pmids:
            print(f"  · {name}: yeni makale yok")
            continue

        try:
            arts = fetch.efetch_articles(cfg, pmids)
        except Exception as e:  # noqa: BLE001
            print(f"  ! {name}: efetch hatası: {e}", file=sys.stderr)
            continue

        for a in arts:
            a.journal_display = name
            a.quartile = j["quartile"]
            a.quartile_note = j.get("quartile_note", "")
            a.default_subspecialty = j.get("default_subspecialty")
        print(f"  ✓ {name}: {len(arts)} makale")
        all_articles.extend(arts)

    return all_articles, flagship_names, scanned


def dedupe(articles):
    """Aynı makale birden fazla ISSN/dergiden gelirse DOI/PMID ile tekille."""
    seen = set()
    out = []
    for a in articles:
        key = a.doi.lower() if a.doi else a.pmid
        if key and key in seen:
            continue
        if key:
            seen.add(key)
        out.append(a)
    return out


def run():
    cfg = Config
    print(f"[Üroloji Radar] {date.today().isoformat()} — son {cfg.LOOKBACK_DAYS} gün taranıyor...\n")

    articles, flagship_names, scanned = collect_articles(cfg)
    articles = dedupe(articles)
    print(f"\nToplam benzersiz makale: {len(articles)}")

    for a in articles:
        classify.classify(a)
        classify.score(a, flagship_names)

    grouped = classify.select_top(articles, cfg.MAX_PER_SUBSPECIALTY)
    total_selected = sum(len(items) for _, items in grouped)
    print(f"Öz seçki sonrası: {total_selected} makale, {len(grouped)} alt dal\n")

    meta = {
        "abstract_maxlen": cfg.ABSTRACT_MAXLEN,
        "quartile_source": QUARTILE_SOURCE,
        "lookback_days": cfg.LOOKBACK_DAYS,
        "journals_scanned": scanned,
        "max_per": cfg.MAX_PER_SUBSPECIALTY,
    }
    html_body = render.render_email(grouped, meta)

    # HTML'i her zaman diske yaz (arşiv + hata ayıklama)
    out_path = os.path.join(os.path.dirname(__file__), "..", "latest_digest.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_body)
    print(f"HTML yazıldı: {out_path}")

    subject = f"{cfg.MAIL_SUBJECT_PREFIX} · {date.today().strftime('%d.%m.%Y')} · {total_selected} makale"

    if cfg.DRY_RUN:
        # Markdown'ı da yaz ki github_issue çıktısını da görebilesin
        md = render.render_markdown(grouped, meta)
        md_path = os.path.join(os.path.dirname(__file__), "..", "latest_digest.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md)
        print(f"Markdown yazıldı: {md_path}")
        print(f"\nDRY_RUN=true — teslim yapılmadı (yöntem: {cfg.DELIVERY}).")
        return 0

    # pages: JSON veriyi site klasörüne yaz (DRY_RUN olsa da olmasa da mantıklı)
    if cfg.DELIVERY == "pages":
        import json
        site_dir = os.path.join(os.path.dirname(__file__), "..", cfg.SITE_DIR)
        os.makedirs(site_dir, exist_ok=True)
        data = render.build_site_data(grouped, meta)
        with open(os.path.join(site_dir, "data.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print(f"\n✓ Site verisi yazıldı: {cfg.SITE_DIR}/data.json ({data['total']} makale)")
        print("  (GitHub Actions bu klasörü Pages'e yayınlayacak.)")
        return 0

    missing = cfg.validate_for_send()
    if missing:
        print(f"\n! Teslim yapılamadı ({cfg.DELIVERY}), eksik ayar: {', '.join(missing)}", file=sys.stderr)
        return 2

    try:
        if cfg.DELIVERY == "github_issue":
            md = render.render_markdown(grouped, meta)
            result = deliver.deliver_github_issue(cfg, subject, md)
        elif cfg.DELIVERY == "resend":
            result = deliver.deliver_resend(cfg, subject, html_body)
        else:  # smtp
            mailer.send_email(cfg, subject, html_body)
            result = f"SMTP ile gönderildi: {', '.join(cfg.mail_recipients())}"
        print(f"\n✓ {result}")
    except Exception as e:  # noqa: BLE001
        print(f"\n! Teslim hatası ({cfg.DELIVERY}): {e}", file=sys.stderr)
        traceback.print_exc()
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(run())
