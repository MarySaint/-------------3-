import os
from twilio.rest import Client
import asyncio

class TwilioNotifier:
    def __init__(self):
        self.account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.from_number = os.getenv('TWILIO_PHONE_NUMBER')
        self.client = Client(self.account_sid, self.auth_token) if self.account_sid and self.auth_token else None

    async def send_sms(self, to: str, message: str):
        if not self.client:
            print("⚠️ Twilio не настроен — SMS не отправлено")
            return False

        loop = asyncio.get_event_loop()
        try:
            await loop.run_in_executor(None, self._send_sms_sync, to, message)
            return True
        except Exception as e:
            print(f"❌ Ошибка отправки SMS: {e}")
            return False

    def _send_sms_sync(self, to: str, message: str):
        self.client.messages.create(
            body=message,
            from_=self.from_number,
            to=to
        )

    async def send_email(self, to: str, subject: str, body: str):
        # Для email можно использовать Twilio SendGrid или SMTP
        # Здесь — заглушка
        print(f"📧 [EMAIL] To: {to}\nSubject: {subject}\nBody: {body}")
        return True