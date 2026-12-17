# yumail

Şüpheli bir e-postayı (`.eml`) inceler, oltalama (phishing) izlerini gösterir ve 0–100 arası risk puanı verir. E-posta hiçbir yere gönderilmez.

## Özellikler

- SPF, DKIM ve DMARC sonuçlarını okur
- Gönderen, Return-Path ve Reply-To uyuşmazlığını yakalar
- Sahte bağlantıları bulur: IP adresi, punycode, kısaltıcı, marka taklidi (`paypal-guvenlik.com`)
- Tehlikeli ekleri işaretler: `.exe`, çift uzantı (`fatura.pdf.exe`), makrolu Office belgesi
- Komut satırı ve tarayıcı arayüzü

## Kurulum

Python 3.10 veya üstü gerekir.

```bash
git clone https://github.com/yusft/yumail.git
cd yumail
pip install -r requirements.txt
```

Komut satırı sürümü ek paket istemez. `requirements.txt` sadece web arayüzü (Flask) ve testler (pytest) içindir.

## Kullanım

```bash
python -m yumail samples/kimlik-avi.eml
python -m yumail samples/kimlik-avi.eml --json
```

Web arayüzü:

```bash
python -m yumail.web
```

Sonra tarayıcıda `http://127.0.0.1:7000` adresini aç ve `.eml` dosyasını seç.

Bir e-postayı `.eml` olarak kaydetmek için: Gmail'de "Orijinali göster > İndir", Outlook'ta "Farklı kaydet".

## Test

```bash
python -m pytest
```

## Sorumluluk Reddi

Bu araç eğitim ve savunma amaçlı geliştirilmiştir. Yalnızca sahibi olduğun ya da test etmek için açık izin aldığın sistemlerde kullan. Aracın kullanımından doğan tüm sorumluluk kullanıcıya aittir; geliştirici, yanlış kullanım veya ortaya çıkabilecek herhangi bir zarardan sorumlu tutulamaz.

## Lisans

MIT
