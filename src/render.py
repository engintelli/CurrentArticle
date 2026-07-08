# -*- coding: utf-8 -*-
"""E-posta HTML'i üretir. Yalnızca inline stil (e-posta istemcisi güvenli)."""
import html
from datetime import date

ACCENT = "#1f3a5f"      # koyu lacivert başlık bandı
ACCENT_LIGHT = "#e8eef5"
Q1_COLOR = "#0a7d3c"
Q2_COLOR = "#8a6d00"
TEXT = "#1a1a1a"
MUTED = "#5a5a5a"
BORDER = "#e0e0e0"


def _esc(s):
    return html.escape(s or "")


def _quartile_badge(q):
    color = Q1_COLOR if q.upper() == "Q1" else Q2_COLOR
    return (
        f'<span style="display:inline-block;background:{color};color:#fff;'
        f'font-size:11px;font-weight:700;padding:2px 7px;border-radius:3px;'
        f'letter-spacing:.3px;">{_esc(q)}</span>'
    )


def _authors_line(authors):
    if not authors:
        return "Yazar bilgisi yok"
    if len(authors) <= 4:
        return _esc(", ".join(authors))
    return _esc(", ".join(authors[:3])) + f' <span style="color:{MUTED}">ve {len(authors)-3} diğer</span>'


def _centers_line(centers):
    if not centers:
        return ""
    shown = centers[:3]
    extra = f" (+{len(centers)-3})" if len(centers) > 3 else ""
    return _esc("; ".join(shown)) + extra


def _abstract_html(text, maxlen):
    if not text:
        return f'<em style="color:{MUTED}">Özet bulunamadı.</em>'
    if maxlen and len(text) > maxlen:
        text = text[:maxlen].rsplit(" ", 1)[0] + "…"
    return _esc(text)


def _article_block(a, abstract_maxlen):
    doi_html = ""
    if a.doi:
        doi_html = (
            f'<a href="{_esc(a.doi_url)}" style="color:{ACCENT};text-decoration:none;'
            f'font-weight:600;">doi:{_esc(a.doi)}</a>'
        )
    else:
        doi_html = f'<span style="color:{MUTED}">DOI yok</span>'

    pubmed_html = (
        f' &nbsp;·&nbsp; <a href="{_esc(a.pubmed_url)}" style="color:{ACCENT};'
        f'text-decoration:none;">PubMed</a>' if a.pmid else ""
    )

    qnote = f' <span style="color:{MUTED};font-size:12px">({_esc(a.quartile_note)})</span>' if a.quartile_note else ""
    centers = _centers_line(a.centers)
    centers_html = (
        f'<div style="color:{MUTED};font-size:13px;margin-top:2px;">🏛 {centers}</div>'
        if centers else ""
    )

    return f"""
    <div style="border:1px solid {BORDER};border-radius:8px;padding:16px 18px;margin:0 0 14px 0;background:#ffffff;">
      <div style="margin-bottom:8px;">
        {_quartile_badge(a.quartile)}
        <span style="font-weight:600;color:{ACCENT};font-size:13px;margin-left:6px;">{_esc(a.journal_display)}</span>{qnote}
        <span style="color:{MUTED};font-size:13px;margin-left:6px;">· {_esc(a.pubdate)}</span>
      </div>
      <div style="font-size:16px;font-weight:700;line-height:1.35;color:{TEXT};margin-bottom:6px;">
        {_esc(a.title)}
      </div>
      <div style="color:{TEXT};font-size:13px;margin-bottom:2px;">👤 {_authors_line(a.authors)}</div>
      {centers_html}
      <div style="color:{TEXT};font-size:13.5px;line-height:1.5;margin-top:10px;">
        {_abstract_html(a.abstract, abstract_maxlen)}
      </div>
      <div style="margin-top:10px;font-size:13px;">{doi_html}{pubmed_html}</div>
    </div>"""


def render_email(grouped, meta):
    """grouped: [(label, [articles]), ...]; meta: dict."""
    today = date.today().strftime("%d.%m.%Y")
    total = sum(len(items) for _, items in grouped)

    sections = []
    for label, items in grouped:
        blocks = "".join(_article_block(a, meta["abstract_maxlen"]) for a in items)
        sections.append(f"""
        <div style="margin:26px 0 8px 0;">
          <div style="font-size:15px;font-weight:800;color:#fff;background:{ACCENT};
                      padding:8px 14px;border-radius:6px;letter-spacing:.3px;">
            {_esc(label)} <span style="font-weight:500;opacity:.85;">· {len(items)}</span>
          </div>
        </div>
        {blocks}""")

    body_sections = "".join(sections) if sections else (
        f'<p style="color:{MUTED};padding:20px;">Bu hafta beyaz listedeki dergilerde '
        f'kriterlere uyan yeni makale bulunamadı.</p>'
    )

    quartile_note = _esc(meta.get("quartile_source", ""))
    lookback = meta.get("lookback_days", 7)
    journals_scanned = meta.get("journals_scanned", 0)

    return f"""<!DOCTYPE html>
<html lang="tr">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"></head>
<body style="margin:0;padding:0;background:{ACCENT_LIGHT};font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;">
  <div style="max-width:720px;margin:0 auto;padding:20px 14px 40px 14px;">

    <div style="background:{ACCENT};border-radius:10px;padding:22px 24px;color:#fff;">
      <div style="font-size:22px;font-weight:800;letter-spacing:.2px;">🔬 Üroloji Radar</div>
      <div style="font-size:14px;opacity:.9;margin-top:4px;">
        Haftalık Q1–Q2 makale özeti · {today}
      </div>
      <div style="font-size:13px;opacity:.8;margin-top:10px;line-height:1.5;">
        Son {lookback} gün · {journals_scanned} dergi tarandı · {total} makale seçildi ·
        alt dal başına en fazla {meta.get('max_per', 3)}
      </div>
    </div>

    {body_sections}

    <div style="margin-top:30px;padding:14px 16px;background:#fff;border:1px solid {BORDER};
                border-radius:8px;color:{MUTED};font-size:12px;line-height:1.6;">
      <b>Yöntem:</b> Kaynak PubMed E-utilities (eklenme tarihi, son {lookback} gün).
      Dergiler önceden onaylanmış Q1–Q2 beyaz listesinden çekilir; makaleler
      başlık/özet/MeSH üzerinden alt dala atanır ve dergi quartili, yayın türü
      (kılavuz/RKÇ/meta-analiz > özgün > diğer) ve güncelliğe göre skorlanıp
      öz seçki yapılır.<br>
      <b>Quartil kaynağı:</b> {quartile_note}. Quartiller yıllık güncellenir;
      canlı değildir.
    </div>

  </div>
</body>
</html>"""


# =====================================================================
# MARKDOWN ÇIKTI (github_issue yöntemi için — GitHub inline CSS'i temizler)
# =====================================================================

_GH_ISSUE_LIMIT = 60000  # GitHub issue gövdesi ~65k; güvenli tavan


def _md_escape(s):
    return (s or "").replace("|", "\\|")


def _md_article(a, abstract_maxlen):
    q = a.quartile
    qnote = f" · {a.quartile_note}" if a.quartile_note else ""
    authors = ", ".join(a.authors[:4]) + (f" ve {len(a.authors)-4} diğer" if len(a.authors) > 4 else "") if a.authors else "Yazar bilgisi yok"
    centers = "; ".join(a.centers[:3]) + (f" (+{len(a.centers)-3})" if len(a.centers) > 3 else "") if a.centers else ""
    abstract = a.abstract or "_Özet bulunamadı._"
    if abstract_maxlen and len(abstract) > abstract_maxlen:
        abstract = abstract[:abstract_maxlen].rsplit(" ", 1)[0] + "…"
    doi = f"[doi:{a.doi}]({a.doi_url})" if a.doi else "DOI yok"
    pubmed = f" · [PubMed]({a.pubmed_url})" if a.pmid else ""

    lines = [
        f"### {_md_escape(a.title)}",
        f"**`{q}`** · *{_md_escape(a.journal_display)}*{qnote} · {a.pubdate}",
        f"👤 {_md_escape(authors)}",
    ]
    if centers:
        lines.append(f"🏛 {_md_escape(centers)}")
    lines.append("")
    lines.append(abstract)
    lines.append("")
    lines.append(f"🔗 {doi}{pubmed}")
    lines.append("")
    return "\n".join(lines)


def render_markdown(grouped, meta):
    from datetime import date
    today = date.today().strftime("%d.%m.%Y")
    total = sum(len(items) for _, items in grouped)
    lookback = meta.get("lookback_days", 7)
    scanned = meta.get("journals_scanned", 0)

    header = [
        f"# 🔬 Üroloji Radar — {today}",
        f"Son **{lookback} gün** · **{scanned} dergi** tarandı · **{total} makale** seçildi "
        f"· alt dal başına en fazla {meta.get('max_per', 3)}",
        "",
        "---",
        "",
    ]

    def build(abstract_maxlen):
        parts = list(header)
        if not grouped:
            parts.append("_Bu hafta kriterlere uyan yeni makale bulunamadı._")
        for label, items in grouped:
            parts.append(f"## {label} · {len(items)}")
            parts.append("")
            for a in items:
                parts.append(_md_article(a, abstract_maxlen))
            parts.append("---")
            parts.append("")
        parts.append(
            f"<sub>Kaynak: PubMed E-utilities. Quartil: {meta.get('quartile_source','')} "
            f"(yıllık güncellenir, canlı değildir).</sub>"
        )
        return "\n".join(parts)

    md = build(meta.get("abstract_maxlen", 0) or 0)
    # GitHub limitini aşarsa özetleri kademeli kısalt
    if len(md) > _GH_ISSUE_LIMIT:
        for cap in (1500, 1000, 700, 500):
            md = build(cap)
            if len(md) <= _GH_ISSUE_LIMIT:
                break
        else:
            md = md[:_GH_ISSUE_LIMIT] + "\n\n_… (uzunluk sınırı nedeniyle kısaltıldı)_"
    return md


# =====================================================================
# GITHUB PAGES için JSON veri (site/index.html bunu okur)
# =====================================================================

def build_site_data(grouped, meta):
    from datetime import datetime, timezone
    groups = []
    for label, items in grouped:
        arts = []
        for a in items:
            arts.append({
                "title": a.title,
                "journal": a.journal_display,
                "quartile": a.quartile,
                "note": a.quartile_note,
                "pubdate": a.pubdate,
                "authors": a.authors,
                "centers": a.centers,
                "abstract": a.abstract,
                "doi": a.doi,
                "pmid": a.pmid,
            })
        groups.append({"label": label, "articles": arts})
    return {
        "generated": datetime.now(timezone.utc).isoformat(),
        "lookback_days": meta.get("lookback_days", 7),
        "journals_scanned": meta.get("journals_scanned", 0),
        "max_per": meta.get("max_per", 3),
        "quartile_source": meta.get("quartile_source", ""),
        "total": sum(len(g["articles"]) for g in groups),
        "groups": groups,
    }
