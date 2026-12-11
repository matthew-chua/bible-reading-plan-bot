"""Telegram message text (pure Python; HTML parse mode)."""

from html import escape

from schedule import PLAN_END, PLAN_START, Reading, biblegateway_bot_url, esv_url

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
PLAN_RANGE = f"{PLAN_START:%d/%m/%Y} – {PLAN_END:%d/%m/%Y}"
DATE_EXAMPLE = "<code>/date 16/09</code>"

HELP_TEXT = (
    "👋 <b>TCC Bible Reading Plan (Jul 2026 – Jun 2027)</b>\n\n"
    "Commands:\n"
    "• /today: today's reading (Singapore time)\n"
    f"• <code>/date DD/MM</code>: reading for a specific date, e.g. {DATE_EXAMPLE}\n"
    "• /help: show this message\n\n"
    f"Readings are Mon – Fri; weekends are for catching up. The plan covers {PLAN_RANGE}."
)

DATE_FORMAT_PROMPT = (
    f"📅 Please send the date as <b>DD/MM</b>, e.g. {DATE_EXAMPLE}.\n"
    f"The plan covers {PLAN_RANGE}."
)


def invalid_date_text(raw: str) -> str:
    return f"⚠️ <b>{escape(raw)}</b> isn't a valid date. Use <b>DD/MM</b>, e.g. {DATE_EXAMPLE}."


def parse_command(text: str) -> tuple[str, str]:
    """Split '/date@MyBot 16/09' into ('/date', '16/09')."""
    head, _, arg = (text or "").strip().partition(" ")
    command = head.split("@", 1)[0].lower()
    return command, arg.strip()


def _a(url: str, label: str) -> str:
    return f'<a href="{escape(url)}">{escape(label)}</a>'


def reading_message(reading: Reading) -> tuple[str, dict | None]:
    """Return (HTML text, reply_markup or None) for a reading lookup."""
    d = reading.day
    title = f"📖 <b>{d:%a} {d.day} {d:%b %Y}</b>"
    if reading.kind == "out_of_range":
        return f"{title}\n\nNo reading is scheduled for this date. The plan covers {PLAN_RANGE}.", None

    title += f" · Week {reading.week_no}"
    if reading.kind == "weekend":
        lines = [
            f"• {WEEKDAYS[i]}: <b>{escape(ref)}</b> ({_a(esv_url(ref), 'ESV.org')} · "
            f"{_a(biblegateway_bot_url(ref), 'BibleGateway Bot')})"
            for i, ref in enumerate(reading.week_readings)
            if ref
        ]
        text = f"{title}\n\nNo new reading today, time to catch up! This week's readings:\n" + "\n".join(lines)
        return text, None

    ref = reading.reference
    text = (
        f"{title}\n\n<b>{escape(ref)}</b>\n\n"
        f"<i>Tip: “Get in BibleGateway Bot” opens @biblegatewaybot with "
        f"<code>/getESV {escape(ref)}</code> typed in. Just tap send.</i>"
    )
    markup = {
        "inline_keyboard": [
            [{"text": "📖 Read on ESV.org", "url": esv_url(ref)}],
            [{"text": "🤖 Get in BibleGateway Bot", "url": biblegateway_bot_url(ref)}],
        ]
    }
    return text, markup
