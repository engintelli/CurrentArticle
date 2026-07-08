# 🔬 Üroloji Radar

Onaylı **Q1–Q2 üroloji dergilerinden** çıkan yeni makaleleri PubMed'den çeker,
**üroloji alt dallarına göre** gruplar, öz seçki yapar. GitHub'da otomatik çalışır.
Her makalede: başlık, dergi, quartil, tarih, yazarlar, merkezler, tam abstract, DOI.

## Ana kullanım: kendi web adresin (GitHub Pages) — mail YOK, parola YOK

Kurunca sana özel bir web adresi (link) oluşur. Telefonunda **yer imine
eklersin**, istediğinde açarsın — hep en güncel bülteni gösterir. Veri her
Pazartesi kendiliğinden tazelenir. Hiçbir e-posta, şifre veya secret gerekmez.

> Neden bu güvenli ve sağlam? Veriyi PubMed'den **sunucu tarafında** (GitHub'ın
> makinesinde) çeker, sana hazır sayfa sunar. Böylece tarayıcı kısıtı (CORS)
> sorunu yaşanmaz ve künye/DOI/özet tam ve doğru gelir.

### Kurulum (tek seferlik, ~10 dk)

**1. Repoyu GitHub'a koy**
Zip'i indir → çıkar → GitHub'da yeni repo aç (Pages'in ücretsiz çalışması için
**Public** seçmen en kolayı; private de olur ama Pages ayrı ayar ister) →
"uploading an existing file" ile `urology-radar` klasörünün **içindeki**
dosyaları sürükle-bırak → **Commit changes**.

**2. Pages'i "GitHub Actions"a ayarla**
Repo → **Settings → Pages** → "Build and deployment" altında **Source: GitHub
Actions** seç. (Kaydetmen yeterli, başka bir şey doldurma.)

**3. İlk çalıştırmayı başlat**
Repo → **Actions** sekmesi → (gerekiyorsa Actions'ı etkinleştir) →
**"Uroloji Radar - Web Sitesi"** → **Run workflow** → **Run workflow**.
2–4 dakika sürer. Bittiğinde iki yeşil onay (build + deploy) görürsün.

**4. Adresini al ve yer imine ekle**
Repo → **Settings → Pages** üstünde adres yazar:
`https://KULLANICI.github.io/REPO/`
Bu linki telefonunda ana ekrana/yer imine ekle. **Bitti.**

Bundan sonra her Pazartesi 09:00'da (TR saati) içerik otomatik yenilenir.
Aradığında en güncelini görmek için linki açman yeterli. Hemen tazelemek
istersen Actions'tan tekrar "Run workflow" dersin.

---

## Alternatif teslim yöntemleri (istersen)

Web sitesi yerine bildirim/mail istersen, `.github/workflows/weekly.yml`
içindeki `DELIVERY: "pages"` satırını değiştir ve ilgili secret'ları gir.
(Bu yöntemler için Pages deploy adımlarını da kaldırman gerekir — sitede
kalmak en pratiği.)

| DELIVERY | Ne gerekir | Nasıl gelir |
|----------|------------|-------------|
| `pages` *(varsayılan)* | hiçbir şey | web adresi |
| `github_issue` | GitHub kullanıcı adın (`GH_ASSIGNEE`) | GitHub bildirim maili |
| `resend` | `RESEND_API_KEY` + `MAIL_TO` | gerçek HTML e-posta |
| `smtp` | `SMTP_USER`/`SMTP_PASS`/`MAIL_TO` | klasik SMTP |

Kod bu yöntemlerin hepsini destekliyor; ayrıntı `src/deliver.py` ve
`src/mailer.py` içinde.

---

## Ayarlar
`.github/workflows/weekly.yml` içindeki `env:`:

| Değişken | Varsayılan | Ne yapar |
|----------|:----------:|----------|
| `LOOKBACK_DAYS` | 7 | Kaç günlük geriye bakılsın |
| `MAX_PER_SUBSPECIALTY` | 3 | Alt dal başına makale |
| `ABSTRACT_MAXLEN` | 0 | 0 = tam abstract |

Gönderim saati: `cron: "0 6 * * 1"` (UTC; 6 = TR 09:00).
NCBI API anahtarı (opsiyonel, hız için): `NCBI_API_KEY` secret'ı ekle.

## Beyaz listeyi güncellemek (yılda 1 kez)
`config/journals.py` senin kontrolünde. Her Haziran JCR çıkınca quartilleri
Clarivate ile kontrol et, Q3'e düşeni sil, yeni Q1–Q2 ekle, commit et.

## Yerel önizleme
`site/index.html` + `site/data.json` bir web sitesidir. Bilgisayarında görmek için:
```bash
export DRY_RUN=false DELIVERY=pages
python src/main.py          # site/data.json'u tazeler (internet gerekir)
cd site && python -m http.server 8000   # sonra tarayıcida localhost:8000
```

## Nasıl çalışıyor?
```
config/journals.py → onayli Q1-Q2 dergiler + alt dal anahtar kelimeleri
src/fetch.py       → PubMed esearch (son 7 gun) + efetch (baslik, abstract, yazar, merkez, DOI)
src/classify.py    → alt dala ata + quartil/tur/guncellik skoru -> oz secki
src/render.py      → site verisi (data.json) + HTML/Markdown ciktilar
site/index.html    → data.json'u okuyup gosteren web paneli
.github/workflows/ → haftalik: cek -> data.json -> GitHub Pages'e yayinla
```

## Dürüst notlar
- **Quartil canlı değil**: JCR yıllık; liste elle güncellenir.
- **Kaynak PubMed**: makale PubMed'e girmemişse o hafta yakalanmaz; birkaç günde
  girer, `LOOKBACK_DAYS` tolere eder.
- **Merkez çıkarımı** best-effort'tur; yazar ve DOI her zaman doğrudur.
