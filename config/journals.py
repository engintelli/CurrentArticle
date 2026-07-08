# -*- coding: utf-8 -*-
"""
ÜROLOJI Q1-Q2 DERGI BEYAZ LISTESI
==================================

Bu dosya sistemin bel kemiğidir. Her hafta yalnızca buradaki dergilerden
makale çekilir. Quartil bilgisi CANLI DEĞİLDİR — JCR (Clarivate) yılda bir
güncellenir. Aşağıdaki quartiller JCR 2024 (Urology & Nephrology kategorisi)
en iyi bilgiye göre girilmiştir.

>>> YAPILMASI GEREKEN (yılda 1 kez, ~2 dk):
    Her Haziran JCR yeni sürümü çıkınca Clarivate JCR erişiminle quartilleri
    kontrol et, aşağıda "quartile" alanını güncelle. Bir dergi alt dalda Q3'e
    düşerse listeden çıkar. Yeni Q1-Q2 dergi eklemek için aynı formatı kullan.

Alan açıklamaları:
    name        : Görünen dergi adı (mail'de yazacak)
    issn        : PubMed sorgusunda kullanılacak ISSN(ler). Birden fazla varsa
                  (print + electronic) hepsini yaz — OR ile sorgulanır, eşleşme
                  şansı artar.
    quartile    : Urology & Nephrology ana branş JCR quartili (Q1 / Q2)
    quartile_note: Alt dal / ikinci kategori quartil bilgisi (opsiyonel, mail'de
                   parantez içinde gösterilir)
    default_subspecialty: Niş dergiler için varsayılan alt dal anahtarı
                  (SUBSPECIALTIES içindeki key). Genel dergilerde None bırak;
                  o zaman makale başlık/özet'ten sınıflanır.

NOT: ISSN'lerde tek harf hatası bile o dergiyi sessizce eler.
     scripts/validate_journals.py çalıştırarak her ISSN'in PubMed'de karşılık
     verdiğini bir kez doğrula.
"""

QUARTILE_SOURCE = "JCR 2024 (Urology & Nephrology) — Clarivate JCR ile doğrulanmalı"

JOURNALS = [
    # ---- GENEL / FLAGSHIP (tüm alt dallara makale çeker, makale bazında sınıflanır) ----
    {"name": "Nature Reviews Urology",        "issn": ["1759-4812", "1759-4820"], "quartile": "Q1", "quartile_note": "", "default_subspecialty": None},
    {"name": "European Urology",              "issn": ["0302-2838", "1873-7560"], "quartile": "Q1", "quartile_note": "", "default_subspecialty": None},
    {"name": "The Journal of Urology",        "issn": ["0022-5347", "1527-3792"], "quartile": "Q1", "quartile_note": "", "default_subspecialty": None},
    {"name": "BJU International",              "issn": ["1464-4096", "1464-410X"], "quartile": "Q1", "quartile_note": "", "default_subspecialty": None},
    {"name": "World Journal of Urology",      "issn": ["0724-4983", "1433-8726"], "quartile": "Q1", "quartile_note": "", "default_subspecialty": None},
    {"name": "European Urology Open Science", "issn": ["2666-1683"],              "quartile": "Q1", "quartile_note": "", "default_subspecialty": None},
    {"name": "European Urology Focus",        "issn": ["2405-4569", "2405-4569"], "quartile": "Q1", "quartile_note": "", "default_subspecialty": None},
    {"name": "Urology (Gold Journal)",        "issn": ["0090-4295", "1527-9995"], "quartile": "Q2", "quartile_note": "", "default_subspecialty": None},
    {"name": "International Journal of Urology","issn": ["0919-8172", "1442-2042"], "quartile": "Q2", "quartile_note": "", "default_subspecialty": None},
    {"name": "Minerva Urology and Nephrology","issn": ["2724-6051", "2724-6442"], "quartile": "Q1", "quartile_note": "", "default_subspecialty": None},
    {"name": "Asian Journal of Urology",      "issn": ["2214-3882", "2214-3890"], "quartile": "Q2", "quartile_note": "", "default_subspecialty": None},

    # ---- ÜRO-ONKOLOJI ----
    {"name": "European Urology Oncology",     "issn": ["2588-9311"],              "quartile": "Q1", "quartile_note": "Onkoloji Q1", "default_subspecialty": "onco_general"},
    {"name": "Prostate Cancer and Prostatic Diseases", "issn": ["1365-7852", "1476-5608"], "quartile": "Q1", "quartile_note": "", "default_subspecialty": "onco_prostate"},
    {"name": "The Prostate",                  "issn": ["0270-4137", "1097-0045"], "quartile": "Q2", "quartile_note": "", "default_subspecialty": "onco_prostate"},
    {"name": "Urologic Oncology: Seminars and Original Investigations", "issn": ["1078-1439", "1873-2496"], "quartile": "Q2", "quartile_note": "", "default_subspecialty": "onco_general"},

    # ---- ENDOÜROLOJI & TAŞ ----
    {"name": "Journal of Endourology",        "issn": ["0892-7790", "1557-900X"], "quartile": "Q2", "quartile_note": "", "default_subspecialty": "endourology_stone"},
    {"name": "Urolithiasis",                  "issn": ["2194-7228", "2194-7236"], "quartile": "Q2", "quartile_note": "", "default_subspecialty": "endourology_stone"},

    # ---- FONKSIYONEL / NÖROÜROLOJI / KADIN ----
    {"name": "Neurourology and Urodynamics",  "issn": ["0733-2467", "1520-6777"], "quartile": "Q2", "quartile_note": "", "default_subspecialty": "functional_neuro"},
    {"name": "International Urogynecology Journal", "issn": ["0937-3462", "1433-3023"], "quartile": "Q2", "quartile_note": "Ob/Gyn Q2", "default_subspecialty": "female_pelvic"},

    # ---- ANDROLOJI & CINSEL SAĞLIK ----
    {"name": "The Journal of Sexual Medicine","issn": ["1743-6095", "1743-6109"], "quartile": "Q1", "quartile_note": "", "default_subspecialty": "andrology_sexual"},
    {"name": "Andrology",                     "issn": ["2047-2919", "2047-2927"], "quartile": "Q1", "quartile_note": "Androloji Q1", "default_subspecialty": "andrology_sexual"},
    {"name": "Sexual Medicine Reviews",       "issn": ["2050-0521"],              "quartile": "Q1", "quartile_note": "", "default_subspecialty": "andrology_sexual"},
    {"name": "The World Journal of Men's Health", "issn": ["2287-4208", "2287-4690"], "quartile": "Q1", "quartile_note": "Androloji Q1", "default_subspecialty": "andrology_sexual"},

    # ---- PEDIATRIK ----
    {"name": "Journal of Pediatric Urology",  "issn": ["1477-5131", "1873-4898"], "quartile": "Q2", "quartile_note": "", "default_subspecialty": "pediatric"},

    # ---- BÖLGESEL / DIĞER Q2 ----
    {"name": "Investigative and Clinical Urology", "issn": ["2466-0493", "2466-054X"], "quartile": "Q2", "quartile_note": "", "default_subspecialty": None},
]


# =====================================================================
# ALT DAL TANIMLARI (mail bu sırayla gruplanır) + SINIFLANDIRMA ANAHTAR KELIMELERI
# =====================================================================
# Genel/flagship dergilerden gelen makaleler başlık + özet + MeSH üzerinden
# aşağıdaki anahtar kelimelerle alt dala atanır. Sıra = öncelik (üstteki kazanır
# eşit skorda). Anahtar kelimeler İngilizce (özetler İngilizce).

SUBSPECIALTIES = [
    ("onco_prostate", "Prostat Kanseri", [
        r"prostate cancer", r"prostatic adenocarcinoma", r"\bPSA\b", r"prostatectomy",
        r"castration[- ]resistant", r"\bmCRPC\b", r"\bmHSPC\b", r"Gleason", r"\bISUP\b",
        r"active surveillance", r"PSMA", r"androgen deprivation", r"prostate-specific",
    ]),
    ("onco_bladder", "Mesane & Üst Üriner Sistem Kanseri", [
        r"bladder cancer", r"urothelial (carcinoma|cancer)", r"\bNMIBC\b", r"\bMIBC\b",
        r"\bBCG\b", r"cystectomy", r"upper tract urothelial", r"\bUTUC\b",
        r"transitional cell", r"intravesical",
    ]),
    ("onco_kidney", "Böbrek Kanseri (RCC)", [
        r"renal cell", r"\bRCC\b", r"kidney cancer", r"renal mass", r"nephrectomy",
        r"renal tumou?r", r"partial nephrectomy", r"clear cell renal",
    ]),
    ("onco_testis_penile", "Testis & Penil Kanser", [
        r"testicular (cancer|tumou?r|germ cell)", r"germ cell tumou?r",
        r"penile (cancer|carcinoma)", r"retroperitoneal lymph node dissection", r"\bRPLND\b",
    ]),
    ("onco_general", "Üro-Onkoloji (Genel)", [
        r"urologic(al)? (oncology|cancer|malignanc)", r"immunotherapy",
        r"checkpoint inhibitor", r"biomarker", r"liquid biopsy",
    ]),
    ("endourology_stone", "Endoüroloji & Taş Hastalığı", [
        r"\bstone\b", r"calcul(i|us)", r"nephrolithiasis", r"urolithiasis",
        r"\bPCNL\b", r"\bRIRS\b", r"ureteroscop", r"\bSWL\b", r"shockwave", r"shock wave",
        r"lithotripsy", r"\blaser\b.*(stone|lithotripsy)", r"\bTUL\b",
    ]),
    ("bph_luts", "BPH & Alt Üriner Sistem (LUTS)", [
        r"\bBPH\b", r"benign prostatic (hyperplasia|obstruction|enlargement)",
        r"\bLUTS\b", r"lower urinary tract symptom", r"\bTURP\b", r"\bHoLEP\b",
        r"\bUroLift\b", r"Rezum", r"prostatic artery embolization", r"\bBPO\b",
    ]),
    ("functional_neuro", "Fonksiyonel & Nöroüroloji", [
        r"overactive bladder", r"\bOAB\b", r"urinary incontinence", r"urgency",
        r"neurogenic bladder", r"urodynamic", r"detrusor", r"sacral neuromodulation",
        r"botulinum", r"onabotulinumtoxin", r"nocturia", r"underactive bladder",
    ]),
    ("female_pelvic", "Kadın Ürolojisi & Pelvik Taban", [
        r"pelvic organ prolapse", r"\bPOP\b", r"stress urinary incontinence", r"\bSUI\b",
        r"mid[- ]?urethral sling", r"\bmesh\b", r"pelvic floor", r"urogyn",
        r"vaginal", r"cystocele",
    ]),
    ("andrology_sexual", "Androloji & Cinsel Sağlık", [
        r"erectile dysfunction", r"\bED\b(?![A-Za-z])", r"male infertility",
        r"semen", r"sperm", r"testosterone", r"hypogonadism", r"Peyronie",
        r"varicocele", r"penile prosthesis", r"sexual (function|health|dysfunction)",
        r"premature ejaculation", r"azoospermia", r"micro[- ]?TESE",
    ]),
    ("pediatric", "Pediatrik Üroloji", [
        r"pediatric", r"paediatric", r"child(ren)?", r"hypospadias", r"vesicoureteral reflux",
        r"\bVUR\b", r"undescended test", r"cryptorchidism", r"posterior urethral valve",
        r"antenatal hydronephrosis", r"neonat", r"infant",
    ]),
    ("reconstruction_trauma", "Rekonstrüksiyon & Travma", [
        r"urethral stricture", r"urethroplasty", r"urethral reconstruction",
        r"genitourinary (trauma|reconstruction)", r"fistula", r"buccal mucosa graft",
        r"ureteral reconstruction", r"Boari flap", r"ileal ureter",
    ]),
    ("transplant_renal", "Transplantasyon & Renal", [
        r"kidney transplant", r"renal transplant", r"living donor", r"allograft",
        r"transplantation", r"donor nephrectomy",
    ]),
    ("infection", "Enfeksiyon", [
        r"urinary tract infection", r"\bUTI\b", r"prostatitis", r"pyelonephritis",
        r"epididymitis", r"Fournier", r"antimicrobial", r"antibiotic resistance",
        r"urosepsis",
    ]),
    ("robotics_tech_ai", "Robotik, Teknoloji & Yapay Zekâ", [
        r"robot[- ]?assisted", r"\bRARP\b", r"\bRARC\b", r"single[- ]?port",
        r"artificial intelligence", r"machine learning", r"deep learning",
        r"\bAI\b(?![A-Za-z])", r"large language model", r"\bLLM\b", r"radiomics",
        r"surgical (robot|technique|innovation)", r"3D printing", r"augmented reality",
    ]),
]

# Hiçbir alt dala girmeyen makaleler için:
FALLBACK_SUBSPECIALTY = ("general_other", "Genel Üroloji / Diğer")
