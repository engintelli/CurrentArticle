# -*- coding: utf-8 -*-
"""
Makaleleri alt dala sınıflandırma + öz seçki skorlama.

Sınıflandırma:
  - Niş dergilerin varsayılan alt dalı (default_subspecialty) vardır; makale
    hiçbir anahtar kelimeye güçlü uymazsa o varsayılana düşer.
  - Genel/flagship dergilerde (default_subspecialty=None) makale mutlaka
    başlık+özet+MeSH'ten sınıflanır; hiçbiri tutmazsa "Genel/Diğer".

Skorlama (alt dal içinde en iyi 2-3'ü seçmek için):
  quartil ağırlığı + flagship bonusu + yayın türü ağırlığı + güncellik
"""
import re
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "config"))
from journals import SUBSPECIALTIES, FALLBACK_SUBSPECIALTY  # noqa: E402

# Anahtar kelime regexlerini önceden derle
_COMPILED = []
for key, label, patterns in SUBSPECIALTIES:
    compiled = [re.compile(p, re.IGNORECASE) for p in patterns]
    _COMPILED.append((key, label, compiled))

_LABEL_BY_KEY = {key: label for key, label, _ in SUBSPECIALTIES}
_LABEL_BY_KEY[FALLBACK_SUBSPECIALTY[0]] = FALLBACK_SUBSPECIALTY[1]

# Alt dal görüntüleme sırası (mail bu sırayla gruplanır)
SUBSPECIALTY_ORDER = [key for key, _, _ in SUBSPECIALTIES] + [FALLBACK_SUBSPECIALTY[0]]


def classify(article):
    """article.subspecialty_key / label alanlarını doldurur."""
    text = article.classify_text
    best_key = None
    best_hits = 0
    for key, label, compiled in _COMPILED:
        hits = sum(1 for rx in compiled if rx.search(text))
        if hits > best_hits:
            best_hits = hits
            best_key = key

    if best_hits > 0:
        article.subspecialty_key = best_key
        article.subspecialty_label = _LABEL_BY_KEY[best_key]
    elif article.default_subspecialty:
        article.subspecialty_key = article.default_subspecialty
        article.subspecialty_label = _LABEL_BY_KEY.get(
            article.default_subspecialty, FALLBACK_SUBSPECIALTY[1]
        )
    else:
        article.subspecialty_key = FALLBACK_SUBSPECIALTY[0]
        article.subspecialty_label = FALLBACK_SUBSPECIALTY[1]
    return article


# --- Skorlama ---
_TYPE_WEIGHTS = [
    (("guideline", "consensus", "practice guideline"), 6.0),
    (("randomized controlled trial", "randomised controlled trial"), 5.0),
    (("meta-analysis", "systematic review"), 4.0),
    (("multicenter study", "clinical trial", "comparative study"), 2.5),
    (("review",), 1.5),
]


def _type_weight(pub_types):
    low = [t.lower() for t in pub_types]
    best = 0.0
    for keys, w in _TYPE_WEIGHTS:
        if any(any(k in t for t in low) for k in keys):
            best = max(best, w)
    return best


def score(article, flagship_names):
    q = 3.0 if article.quartile.upper() == "Q1" else 1.5  # Q2 -> 1.5
    flagship = 2.0 if article.journal_display in flagship_names else 0.0
    typ = _type_weight(article.pub_types)
    # Güncellik: sıralama tarihindeki tie-break için küçük katkı zaten var,
    # burada özetin varlığı da bir kalite sinyali (özetsiz kayıtlar geri planda)
    has_abstract = 0.5 if article.abstract else 0.0
    article.score = q + flagship + typ + has_abstract
    return article.score


def select_top(articles, max_per_subspecialty):
    """Alt dala göre grupla, her grupta skora göre en iyi N'i seç.

    Döndürür: OrderedDict benzeri list [(label, [articles...]), ...]
    SUBSPECIALTY_ORDER sırasında, boş gruplar atlanır.
    """
    buckets = {}
    for a in articles:
        buckets.setdefault(a.subspecialty_key, []).append(a)

    result = []
    for key in SUBSPECIALTY_ORDER:
        group = buckets.get(key)
        if not group:
            continue
        group.sort(key=lambda x: (x.score, x.pubdate_sort), reverse=True)
        top = group[:max_per_subspecialty]
        result.append((_LABEL_BY_KEY[key], top))
    return result
