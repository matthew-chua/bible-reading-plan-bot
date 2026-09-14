"""TCC 2026 Personal Bible Reading Plan (Jul - Dec).

Pure Python (no Workers imports) so it can be tested locally with pytest.
"""

import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote, quote_plus

SGT = timezone(timedelta(hours=8))
PLAN_YEAR = 2026
FIRST_WEEK_NO = 27

# Each week starts on Monday; the five readings are for Mon-Fri.
WEEKS: list[tuple[date, list[str]]] = [
    (date(2026, 6, 29), ["Isaiah 45-46", "Isaiah 47-48", "Isaiah 49-50", "Isaiah 51-52", "Isaiah 53-54"]),
    (date(2026, 7, 6), ["Isaiah 55-56", "Isaiah 57-58", "Isaiah 59-60", "Isaiah 61-62", "Isaiah 63-64"]),
    (date(2026, 7, 13), ["Isaiah 65-66", "1 Thessalonians 1-2", "1 Thessalonians 3-4", "1 Thessalonians 5; Jeremiah 1", "Jeremiah 2-3"]),
    (date(2026, 7, 20), ["Jeremiah 4-5", "Jeremiah 6-7", "Jeremiah 8-9", "Jeremiah 10-11", "Jeremiah 12-13"]),
    (date(2026, 7, 27), ["Jeremiah 14-15", "Jeremiah 16-17", "Jeremiah 18-19", "Jeremiah 20-21", "Jeremiah 22-23"]),
    (date(2026, 8, 3), ["Jeremiah 24-25", "Jeremiah 26-27", "Jeremiah 28-29", "Jeremiah 30-31", "Jeremiah 32-33"]),
    (date(2026, 8, 10), ["Jeremiah 34-35", "Jeremiah 36-37", "Jeremiah 38-39", "Jeremiah 40-41", "Jeremiah 42-43"]),
    (date(2026, 8, 17), ["Jeremiah 44-45", "Jeremiah 46-47", "Jeremiah 48-49", "Jeremiah 50-51", "Jeremiah 52; 2 Thessalonians 1"]),
    (date(2026, 8, 24), ["2 Thessalonians 2-3", "Lamentations 1-2", "Lamentations 3-4", "Lamentations 5; John 1", "John 2-3"]),
    (date(2026, 8, 31), ["John 4-5", "John 6-7", "John 8-9", "John 10-11", "John 12-13"]),
    (date(2026, 9, 7), ["John 14-15", "John 16-17", "John 18-19", "John 20-21", "Ezekiel 1-2"]),
    (date(2026, 9, 14), ["Ezekiel 3-4", "Ezekiel 5-6", "Ezekiel 7-8", "Ezekiel 9-10", "Ezekiel 11-12"]),
    (date(2026, 9, 21), ["Ezekiel 13-14", "Ezekiel 15-16", "Ezekiel 17-18", "Ezekiel 19-20", "Ezekiel 21-22"]),
    (date(2026, 9, 28), ["Ezekiel 23-24", "Ezekiel 25-26", "Ezekiel 27-28", "Ezekiel 29-30", "Ezekiel 31-32"]),
    (date(2026, 10, 5), ["Ezekiel 33-34", "Ezekiel 35-36", "Ezekiel 37-38", "Ezekiel 39-40", "Ezekiel 41-42"]),
    (date(2026, 10, 12), ["Ezekiel 43-44", "Ezekiel 45-46", "Ezekiel 47-48", "Mark 1-2", "Mark 3-4"]),
    (date(2026, 10, 19), ["Mark 5-6", "Mark 7-8", "Mark 9-10", "Mark 11-12", "Mark 13-14"]),
    (date(2026, 10, 26), ["Mark 15-16", "Daniel 1-2", "Daniel 3-4", "Daniel 5-6", "Daniel 7-8"]),
    (date(2026, 11, 2), ["Daniel 9-10", "Daniel 11-12", "Hosea 1-2", "Hosea 3-4", "Hosea 5-6"]),
    (date(2026, 11, 9), ["Hosea 7-8", "Hosea 9-10", "Hosea 11-12", "Hosea 13-14", "Joel 1-2"]),
    (date(2026, 11, 16), ["Joel 3; Amos 1", "Amos 2-3", "Amos 4-5", "Amos 6-7", "Amos 8-9"]),
    (date(2026, 11, 23), ["Galatians 1-2", "Galatians 3-4", "Galatians 5-6", "Obadiah 1; Jonah 1", "Jonah 2-3"]),
    (date(2026, 11, 30), ["Jonah 4; Micah 1", "Micah 2-3", "Micah 4-5", "Micah 6-7", "Nahum 1-2"]),
    (date(2026, 12, 7), ["Nahum 3; Habakkuk 1", "Habakkuk 2-3", "Zephaniah 1-2", "Zephaniah 3; Haggai 1", "Haggai 2; Zechariah 1"]),
    (date(2026, 12, 14), ["Zechariah 2-3", "Zechariah 4-5", "Zechariah 6-7", "Zechariah 8-9", "Zechariah 10-11"]),
    (date(2026, 12, 21), ["Zechariah 12-13", "Zechariah 14; Malachi 1", "Malachi 2-3", "Malachi 4; Song of Solomon 1", "Song of Solomon 2-3"]),
    (date(2026, 12, 28), ["Song of Solomon 4-5", "Song of Solomon 6-7", "Song of Solomon 8; Hebrews 1"]),
]

PLAN_START = WEEKS[0][0]
PLAN_END = WEEKS[-1][0] + timedelta(days=len(WEEKS[-1][1]) - 1)


@dataclass
class Reading:
    kind: str  # "weekday" | "weekend" | "out_of_range"
    day: date
    week_no: int | None = None
    reference: str | None = None
    week_readings: list[str] = field(default_factory=list)


def sgt_today(now: datetime | None = None) -> date:
    now = now or datetime.now(timezone.utc)
    return now.astimezone(SGT).date()


def reading_for(day: date) -> Reading:
    for i, (monday, readings) in enumerate(WEEKS):
        offset = (day - monday).days
        if not 0 <= offset < 7:
            continue
        week_no = FIRST_WEEK_NO + i
        if offset >= 5:
            return Reading("weekend", day, week_no, week_readings=readings)
        if offset >= len(readings):
            break
        return Reading("weekday", day, week_no, readings[offset], readings)
    return Reading("out_of_range", day)


def esv_url(reference: str) -> str:
    return f"https://www.esv.org/{quote_plus(reference)}/"


def biblegateway_bot_url(reference: str) -> str:
    """t.me link that opens @biblegatewaybot with '/getESV <reference>' pre-typed."""
    return f"https://t.me/biblegatewaybot?text={quote(f'/getESV {reference}', safe='')}"


class DateParseError(ValueError):
    def __init__(self, kind: str, raw: str):
        super().__init__(f"{kind}: {raw!r}")
        self.kind = kind  # "format" | "invalid"
        self.raw = raw


_DDMM = re.compile(r"^(\d{1,2})/(\d{1,2})$")


def parse_ddmm(text: str) -> date:
    """Parse a strict DD/MM date (year is always the plan year)."""
    raw = (text or "").strip()
    match = _DDMM.match(raw)
    if not match:
        raise DateParseError("format", raw)
    day, month = int(match.group(1)), int(match.group(2))
    try:
        return date(PLAN_YEAR, month, day)
    except ValueError:
        raise DateParseError("invalid", raw) from None
