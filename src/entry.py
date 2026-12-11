import hmac
import json

from workers import Response, WorkerEntrypoint, fetch

from messages import (
    DATE_FORMAT_PROMPT,
    HELP_TEXT,
    invalid_date_text,
    parse_command,
    reading_message,
)
from schedule import DateParseError, parse_ddmm, reading_for, sgt_today


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        if request.method != "POST":
            return Response("Not found", status=404)

        secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token") or ""
        if not hmac.compare_digest(secret, str(self.env.WEBHOOK_SECRET)):
            return Response("Forbidden", status=403)

        try:
            update = await request.json()
            await self.handle_update(update)
        except Exception as exc:  # Always 200 so Telegram doesn't retry forever.
            print(f"Error handling update: {exc!r}")
        return Response("ok")

    async def handle_update(self, update):
        message = update.get("message") or {}
        chat_id = (message.get("chat") or {}).get("id")
        text = message.get("text")
        if chat_id is None or not text:
            return

        command, arg = parse_command(text)
        if command in ("/start", "/help"):
            await self.send(chat_id, HELP_TEXT)
        elif command == "/today":
            await self.send(chat_id, *reading_message(reading_for(sgt_today())))
        elif command == "/date":
            try:
                day = parse_ddmm(arg, sgt_today())
            except DateParseError as err:
                reply = DATE_FORMAT_PROMPT if err.kind == "format" else invalid_date_text(err.raw)
                await self.send(chat_id, reply)
                return
            await self.send(chat_id, *reading_message(reading_for(day)))
        elif text.startswith("/"):
            await self.send(chat_id, HELP_TEXT)

    async def send(self, chat_id, text, reply_markup=None):
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "link_preview_options": {"is_disabled": True},
        }
        if reply_markup:
            payload["reply_markup"] = reply_markup
        resp = await fetch(
            f"https://api.telegram.org/bot{self.env.TELEGRAM_BOT_TOKEN}/sendMessage",
            method="POST",
            headers={"Content-Type": "application/json"},
            body=json.dumps(payload),
        )
        if resp.status != 200:
            print(f"Telegram sendMessage failed ({resp.status}): {await resp.text()}")
