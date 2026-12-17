import mimetypes
import os
import smtplib
import ssl
import sys
import time
from email.message import EmailMessage
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


DEFAULT_SUBJECT = "Başvuru / Bilgilendirme"
DEFAULT_BODY = """Merhaba,

Bu e-posta toplu e-posta otomasyonu aracı üzerinden gönderilmiştir.

Saygılarımla,
[Ad Soyad]
Telefon: [Telefon]
E-posta: [E-posta]
"""


def _is_truthy(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "evet"}


def load_recipients() -> list[str]:
    """Alıcı listesini RECIPIENTS ortam değişkeninden veya RECIPIENTS_FILE dosyasından okur."""
    raw_env = os.getenv("RECIPIENTS", "").strip()
    if raw_env:
        return [item.strip() for item in raw_env.split(",") if item.strip()]

    recipients_file = Path(os.getenv("RECIPIENTS_FILE", "recipients.txt"))
    if recipients_file.is_file():
        lines = recipients_file.read_text(encoding="utf-8").splitlines()
        return [
            line.strip()
            for line in lines
            if line.strip() and not line.strip().startswith("#")
        ]

    return []


def load_message_body() -> str:
    """Mesaj gövdesini MAIL_BODY_FILE dosyasından veya varsayılan şablondan okur."""
    body_file = os.getenv("MAIL_BODY_FILE", "").strip()
    if body_file:
        path = Path(body_file)
        if not path.is_file():
            raise SystemExit(f"Hata: Mesaj dosyası bulunamadı: {path}")
        return path.read_text(encoding="utf-8")
    return os.getenv("MAIL_BODY", DEFAULT_BODY)


def attach_file_if_configured(msg: EmailMessage, attachment_path: str) -> None:
    """ATTACHMENT_PATH belirtilmişse dosyayı MIME türüyle e-postaya ekler."""
    if not attachment_path:
        return

    path = Path(attachment_path)
    if not path.is_file():
        raise SystemExit(f"Hata: Ek dosya bulunamadı: {path}")

    mime_type, _ = mimetypes.guess_type(path.name)
    maintype, subtype = (mime_type or "application/pdf").split("/", 1)

    with path.open("rb") as file_obj:
        msg.add_attachment(
            file_obj.read(),
            maintype=maintype,
            subtype=subtype,
            filename=path.name,
        )


def build_message(
    sender: str,
    recipient: str,
    subject: str,
    body: str,
    attachment_path: str,
) -> EmailMessage:
    """Tek bir alıcı için EmailMessage nesnesi oluşturur."""
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content(body)
    attach_file_if_configured(msg, attachment_path)
    return msg


def main() -> None:
    dry_run = "--dry-run" in sys.argv or _is_truthy(os.getenv("DRY_RUN"))

    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "465"))
    sender_email = os.getenv("SMTP_EMAIL", "").strip()
    app_password = os.getenv("SMTP_APP_PASSWORD", "").strip()
    attachment_path = os.getenv("ATTACHMENT_PATH", "").strip()
    subject = os.getenv("MAIL_SUBJECT", DEFAULT_SUBJECT).strip()
    delay_seconds = float(os.getenv("SEND_DELAY_SECONDS", "10"))

    recipients = load_recipients()
    if not recipients:
        raise SystemExit(
            "Hata: Alıcı listesi boş. RECIPIENTS ortam değişkenini veya recipients.txt dosyasını doldurun."
        )

    if not dry_run and (not sender_email or not app_password):
        raise SystemExit(
            "Hata: SMTP_EMAIL ve SMTP_APP_PASSWORD ortam değişkenleri zorunludur (.env dosyasını kontrol edin)."
        )

    body = load_message_body()

    if dry_run:
        sample_sender = sender_email or "ornek@example.com"
        _ = build_message(sample_sender, recipients[0], subject, body, attachment_path)
        print(
            f"[DRY-RUN] Sunucu={smtp_host}:{smtp_port} | Alıcı sayısı={len(recipients)} "
            f"| Konu='{subject}' | Ek={'Var' if attachment_path else 'Yok'}"
        )
        return

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context) as server:
        server.login(sender_email, app_password)

        for index, recipient in enumerate(recipients):
            msg = build_message(sender_email, recipient, subject, body, attachment_path)
            try:
                server.send_message(msg)
                print(f"[OK] Gönderildi: {recipient}")
            except Exception as exc:
                print(f"[HATA] {recipient} -> {exc}")

            if index < len(recipients) - 1 and delay_seconds > 0:
                time.sleep(delay_seconds)


if __name__ == "__main__":
    main()
