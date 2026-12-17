# Toplu E-posta Otomasyonu

Python standart kütüphaneleri (`smtplib`, `ssl`, `email.message`) ile SMTP üzerinden güvenli, bekleme süreli (rate-limited) ve opsiyonel ekli toplu e-posta gönderim aracı.

## Özellikler

- `os.getenv()` ve `.env` desteği ile kimlik bilgilerini koddan tamamen ayrı tutma
- `recipients.txt` dosyası veya `RECIPIENTS` ortam değişkeni ile dinamik alıcı listesi
- Opsiyonel ek dosya (CV vb.) desteği ve otomatik MIME türü algılama
- Özel konu (`MAIL_SUBJECT`) ve dış dosya üzerinden mesaj gövdesi (`MAIL_BODY_FILE`) okuma
- Gönderimler arası ayarlanabilir bekleme süresi (`SEND_DELAY_SECONDS`)
- Gerçek SMTP bağlantısı kurmadan yapılandırmayı doğrulayan `--dry-run` modu

## Kullanılan Teknolojiler

- Python 3.10+
- `smtplib`, `ssl`, `email.message`, `mimetypes` (standart kütüphane)
- `python-dotenv`

## Kurulum

1. Sanal ortam oluşturun ve bağımlılıkları yükleyin:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

2. Örnek yapılandırma dosyalarını kopyalayın:

```bash
cp .env.example .env
cp recipients.example.txt recipients.txt
# Windows PowerShell:
# Copy-Item .env.example .env
# Copy-Item recipients.example.txt recipients.txt
```

3. `.env` dosyasına kendi SMTP bilgilerinizi ve Gmail kullanıyorsanız **Uygulama Şifresi**ni (App Password) girin. `recipients.txt` içine hedef e-posta adreslerini ekleyin.

> **Güvenlik Notu:** `.env`, `recipients.txt` ve `*.pdf` dosyaları `.gitignore` ile sürüm kontrolünden hariç tutulmuştur; gizli anahtarları veya gerçek alıcı listelerini kesinlikle depoya eklemeyin.

## Çalıştırma

Önce gerçek gönderim yapmadan yapılandırmayı test edin:

```bash
python toplu_mail_gönderme.py --dry-run
```

Hazır olduğunuzda gönderimi başlatın:

```bash
python toplu_mail_gönderme.py
```
