# -*- coding: utf-8 -*-
"""
PubMed E-utilities üzerinden dergi bazlı makale çekme + XML ayrıştırma.

Akış:
  1) esearch  : Bir derginin ISSN'leriyle son N gün içinde PubMed'e eklenen
                makalelerin PMID'lerini bul (datetype=edat, reldate=N).
  2) efetch   : PMID'leri toplu çekip XML'den başlık, özet, yazar, merkez,
                DOI, yayın türü ve MeSH bilgilerini ayrıştır.

Yalnızca standart kütüphane + requests kullanır.
"""
import time
import html
import xml.etree.ElementTree as ET
from urllib.parse import urlencode

import requests

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


class Article:
    __slots__ = (
        "pmid", "title", "abstract", "journal", "journal_display", "quartile",
        "quartile_note", "pubdate", "pubdate_sort", "doi", "authors",
        "centers", "pub_types", "mesh", "default_subspecialty",
        "subspecialty_key", "subspecialty_label", "score",
    )

    def __init__(self):
        self.pmid = ""
        self.title = ""
        self.abstract = ""
        self.journal = ""
        self.journal_display = ""
        self.quartile = ""
        self.quartile_note = ""
        self.pubdate = ""
        self.pubdate_sort = "0000-00-00"
        self.doi = ""
        self.authors = []          # list of "Surname AB"
        self.centers = []          # list of institution strings
        self.pub_types = []
        self.mesh = []
        self.default_subspecialty = None
        self.subspecialty_key = None
        self.subspecialty_label = None
        self.score = 0.0

    @property
    def doi_url(self):
        return f"https://doi.org/{self.doi}" if self.doi else ""

    @property
    def pubmed_url(self):
        return f"https://pubmed.ncbi.nlm.nih.gov/{self.pmid}/" if self.pmid else ""

    @property
    def classify_text(self):
        return " ".join([self.title, self.abstract, " ".join(self.mesh)]).lower()


def _params(cfg, extra):
    base = {"tool": cfg.NCBI_TOOL, "email": cfg.NCBI_EMAIL}
    if cfg.NCBI_API_KEY:
        base["api_key"] = cfg.NCBI_API_KEY
    base.update(extra)
    return base


def _sleep(cfg):
    # API anahtarı yoksa 3 istek/sn sınırı -> güvenli aralık.
    time.sleep(0.12 if cfg.NCBI_API_KEY else 0.34)


def esearch_pmids(cfg, issn_list, retmax=100):
    """Bir derginin ISSN'leri için son LOOKBACK_DAYS içinde eklenen PMID'ler."""
    issn_query = " OR ".join(f"{issn}[IS]" for issn in issn_list)
    term = f"({issn_query})"
    params = _params(cfg, {
        "db": "pubmed",
        "term": term,
        "retmax": str(retmax),
        "retmode": "json",
        "datetype": "edat",
        "reldate": str(cfg.LOOKBACK_DAYS),
        "sort": "date",
    })
    url = f"{EUTILS}/esearch.fcgi?{urlencode(params)}"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    data = r.json()
    _sleep(cfg)
    return data.get("esearchresult", {}).get("idlist", [])


def efetch_articles(cfg, pmids):
    """PMID listesini efetch ile çekip Article nesnelerine ayrıştır."""
    if not pmids:
        return []
    params = _params(cfg, {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
    })
    url = f"{EUTILS}/efetch.fcgi"
    r = requests.post(url, data=params, timeout=60)
    r.raise_for_status()
    _sleep(cfg)
    return _parse_efetch_xml(r.text)


def _text(el):
    return "".join(el.itertext()).strip() if el is not None else ""


def _parse_efetch_xml(xml_text):
    articles = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return articles

    for pa in root.findall(".//PubmedArticle"):
        art = Article()
        medline = pa.find("./MedlineCitation")
        if medline is None:
            continue
        art.pmid = _text(medline.find("./PMID"))

        article_el = medline.find("./Article")
        if article_el is None:
            continue

        # Başlık
        art.title = html.unescape(_text(article_el.find("./ArticleTitle"))) or "(başlık yok)"

        # Özet (etiketli bölümleri birleştir)
        abstract_parts = []
        for ab in article_el.findall("./Abstract/AbstractText"):
            label = ab.get("Label")
            txt = _text(ab)
            if not txt:
                continue
            abstract_parts.append(f"{label}: {txt}" if label else txt)
        art.abstract = html.unescape(" ".join(abstract_parts))

        # Dergi + ISSN
        journal_el = article_el.find("./Journal")
        if journal_el is not None:
            art.journal = _text(journal_el.find("./Title"))

        # Yayın tarihi
        art.pubdate, art.pubdate_sort = _extract_pubdate(article_el, medline)

        # DOI
        art.doi = _extract_doi(article_el, pa)

        # Yazarlar + merkezler
        art.authors, art.centers = _extract_authors_centers(article_el)

        # Yayın türleri
        for pt in article_el.findall("./PublicationTypeList/PublicationType"):
            t = _text(pt)
            if t:
                art.pub_types.append(t)

        # MeSH
        for mh in medline.findall("./MeshHeadingList/MeshHeading/DescriptorName"):
            t = _text(mh)
            if t:
                art.mesh.append(t)

        articles.append(art)

    return articles


_MONTHS = {
    "jan": "01", "feb": "02", "mar": "03", "apr": "04", "may": "05", "jun": "06",
    "jul": "07", "aug": "08", "sep": "09", "oct": "10", "nov": "11", "dec": "12",
}


def _extract_pubdate(article_el, medline):
    """(görünen_tarih, sıralama_tarihi_YYYY-MM-DD) döndürür."""
    # Önce ArticleDate (elektronik yayın), yoksa Journal PubDate.
    for path in ("./ArticleDate", "./Journal/JournalIssue/PubDate"):
        el = article_el.find(path)
        if el is None:
            continue
        y = _text(el.find("./Year"))
        m = _text(el.find("./Month"))
        d = _text(el.find("./Day"))
        medline_date = _text(el.find("./MedlineDate"))
        if y:
            mm = _norm_month(m)
            dd = d.zfill(2) if d.isdigit() else "01"
            disp = "-".join(x for x in [y, m, d] if x) or y
            return disp, f"{y}-{mm}-{dd}"
        if medline_date:
            # örn "2024 Jan-Feb"
            parts = medline_date.split()
            yy = parts[0] if parts and parts[0].isdigit() else "0000"
            return medline_date, f"{yy}-01-01"
    return "", "0000-00-00"


def _norm_month(m):
    if not m:
        return "01"
    if m.isdigit():
        return m.zfill(2)
    return _MONTHS.get(m[:3].lower(), "01")


def _extract_doi(article_el, pubmed_article):
    for eloc in article_el.findall("./ELocationID"):
        if eloc.get("EIdType") == "doi":
            v = _text(eloc)
            if v:
                return v
    for aid in pubmed_article.findall(".//ArticleIdList/ArticleId"):
        if aid.get("IdType") == "doi":
            v = _text(aid)
            if v:
                return v
    return ""


_INSTITUTION_HINTS = (
    "university", "univ", "hospital", "hôpital", "institute", "institut",
    "clinic", "klinik", "center", "centre", "college", "school of medicine",
    "medical center", "cancer center", "foundation", "trust",
)


def _extract_authors_centers(article_el):
    authors = []
    centers = []
    seen_centers = set()
    for author in article_el.findall("./AuthorList/Author"):
        last = _text(author.find("./LastName"))
        initials = _text(author.find("./Initials"))
        collective = _text(author.find("./CollectiveName"))
        if last:
            authors.append(f"{last} {initials}".strip())
        elif collective:
            authors.append(collective)

        for aff in author.findall("./AffiliationInfo/Affiliation"):
            inst = _shorten_affiliation(_text(aff))
            if inst and inst.lower() not in seen_centers:
                seen_centers.add(inst.lower())
                centers.append(inst)
    return authors, centers


def _shorten_affiliation(aff):
    """Uzun afiliasyon metninden kurum adını çıkarmaya çalışır (best-effort)."""
    if not aff:
        return ""
    # E-posta ve fazla boşlukları temizle
    aff = aff.split("Electronic address")[0]
    segments = [s.strip() for s in aff.split(",") if s.strip()]
    for seg in segments:
        low = seg.lower()
        if any(h in low for h in _INSTITUTION_HINTS):
            return seg
    # Bulunamazsa ilk 2 segmenti ver
    return ", ".join(segments[:2]) if segments else aff[:120]
