# yumail

`.eml` uzantılı bir e-postayı inceleyip kimlik avı (phishing) izlerini kanıtıyla gösterir ve 0–100 risk skoru verir. E-posta hiçbir yere gönderilmez; her şey yerelde çalışır.

## Ne kontrol eder

- **Kimlik doğrulama:** `Authentication-Results` başlığından SPF, DKIM, DMARC sonuçları.
- **Gönderen tutarlılığı:** `From`, `Return-Path` ve `Reply-To` alan adları uyuşuyor mu; görünen ada sahte marka adı gömülmüş mü.
- **Bağlantılar:** IP'ye giden adres, punycode (`xn--`), `@` ile gizlenmiş hedef, kısaltıcı, marka taklidi (paypal-guvenlik gibi), ve bağlantı metninin gerçek hedefi gizlemesi.
- **Ekler:** çalıştırılabilir dosyalar, çift uzantı (`fatura.pdf.exe`), makrolu Office belgeleri, HTML ekleri.

Her bulgu önem derecesine göre puan ekler: Temiz < 15, Dikkat 15+, Şüpheli 40+, Tehlikeli 70+.

## Kullanım

Çekirdek analiz yalnızca Python 3.10+ standart kütüphanesini kullanır; bağımlılık gerekmez.

```bash
python -m yumail samples/kimlik-avi.eml        # okunur rapor
python -m yumail samples/kimlik-avi.eml --json # JSON
```

Tarayıcı arayüzü (dosya sürükle-bırak, içerik diske yazılmaz):

```bash
pip install flask
python -m yumail.web        # http://127.0.0.1:7000
```

## Test

```bash
pip install pytest
python -m pytest
```

## Yapı

```
yumail/
  parser.py        .eml -> alanlar (başlık, gövde, ekler)
  headers.py       SPF/DKIM/DMARC + gönderen tutarlılığı
  links.py         bağlantı çıkarma + kimlik avı işaretleri
  attachments.py   ek dosya risk kontrolü
  model.py         bulgu ve skor modeli
  cli.py / web.py  komut satırı ve tarayıcı arayüzü
samples/           bir temiz, bir kimlik avı örneği
tests/             pytest
```

## Sınırlar

Başlıklardaki SPF/DKIM/DMARC sonuçlarını alan adının canlı kaydını sorgulamadan, e-postayı teslim eden sunucunun yazdığı haliyle okur. Bağlantıları ziyaret etmez, ekleri açmaz; yalnızca üstbilgi ve adlara bakar. Karar bir ipucudur, kesin hüküm değildir.

## Lisans

MIT
