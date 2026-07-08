# -*- coding: utf-8 -*-
"""
Beyaz listedeki her ISSN'in PubMed'de karşılık verdiğini bir kez doğrular.
ISSN yazım hatası olan dergiler burada 0 sonuç verir -> düzeltirsin.

Kullanım:
  python scripts/validate_journals.py
"""
import os
import sys
import time
from urllib.parse import urlencode
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "config"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from journals import JOURNALS   # noqa: E402
from config import Config       # noqa: E402

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def count_for_issn(issn):
    params = {"db": "pubmed", "term": f"{issn}[IS]", "retmax": "0", "retmode": "json",
              "tool": Config.NCBI_TOOL, "email": Config.NCBI_EMAIL}
    if Config.NCBI_API_KEY:
        params["api_key"] = Config.NCBI_API_KEY
    r = requests.get(f"{EUTILS}/esearch.fcgi?{urlencode(params)}", timeout=30)
    r.raise_for_status()
    return int(r.json().get("esearchresult", {}).get("count", "0"))


def main():
    print("ISSN doğrulaması (toplam PubMed kayıt sayısı):\n")
    problems = []
    for j in JOURNALS:
        counts = []
        for issn in j["issn"]:
            try:
                c = count_for_issn(issn)
            except Exception as e:  # noqa: BLE001
                c = -1
                print(f"  ! {issn} sorgu hatası: {e}", file=sys.stderr)
            counts.append((issn, c))
            time.sleep(0.34 if not Config.NCBI_API_KEY else 0.12)
        total = sum(c for _, c in counts if c > 0)
        flag = "" if total > 0 else "   <-- ⚠ HIÇ KAYIT YOK, ISSN'i kontrol et"
        detail = ", ".join(f"{i}:{c}" for i, c in counts)
        print(f"  {'✓' if total>0 else '✗'} {j['name']:<48} [{detail}]{flag}")
        if total == 0:
            problems.append(j["name"])

    print()
    if problems:
        print(f"⚠ {len(problems)} dergide sorun: {', '.join(problems)}")
        sys.exit(1)
    print("Tüm dergiler doğrulandı ✓")


if __name__ == "__main__":
    main()
