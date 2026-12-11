"""TCC Personal Bible Reading Plans: 2026 (Jul - Dec) and 2027 (Jan - Jun).

Pure Python (no Workers imports) so it can be tested locally with pytest.
"""

import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote, quote_plus

SGT = timezone(timedelta(hours=8))

# (week no., Monday, Mon-Fri readings). None, or a short list, means no reading that day.
WEEKS: list[tuple[int, date, list[str | None]]] = [
    # TCC 2026 plan (Jul - Dec)
    (27, date(2026, 6, 29), ["Isaiah 45-46", "Isaiah 47-48", "Isaiah 49-50", "Isaiah 51-52", "Isaiah 53-54"]),
    (28, date(2026, 7, 6), ["Isaiah 55-56", "Isaiah 57-58", "Isaiah 59-60", "Isaiah 61-62", "Isaiah 63-64"]),
    (29, date(2026, 7, 13), ["Isaiah 65-66", "1 Thessalonians 1-2", "1 Thessalonians 3-4", "1 Thessalonians 5; Jeremiah 1", "Jeremiah 2-3"]),
    (30, date(2026, 7, 20), ["Jeremiah 4-5", "Jeremiah 6-7", "Jeremiah 8-9", "Jeremiah 10-11", "Jeremiah 12-13"]),
    (31, date(2026, 7, 27), ["Jeremiah 14-15", "Jeremiah 16-17", "Jeremiah 18-19", "Jeremiah 20-21", "Jeremiah 22-23"]),
    (32, date(2026, 8, 3), ["Jeremiah 24-25", "Jeremiah 26-27", "Jeremiah 28-29", "Jeremiah 30-31", "Jeremiah 32-33"]),
    (33, date(2026, 8, 10), ["Jeremiah 34-35", "Jeremiah 36-37", "Jeremiah 38-39", "Jeremiah 40-41", "Jeremiah 42-43"]),
    (34, date(2026, 8, 17), ["Jeremiah 44-45", "Jeremiah 46-47", "Jeremiah 48-49", "Jeremiah 50-51", "Jeremiah 52; 2 Thessalonians 1"]),
    (35, date(2026, 8, 24), ["2 Thessalonians 2-3", "Lamentations 1-2", "Lamentations 3-4", "Lamentations 5; John 1", "John 2-3"]),
    (36, date(2026, 8, 31), ["John 4-5", "John 6-7", "John 8-9", "John 10-11", "John 12-13"]),
    (37, date(2026, 9, 7), ["John 14-15", "John 16-17", "John 18-19", "John 20-21", "Ezekiel 1-2"]),
    (38, date(2026, 9, 14), ["Ezekiel 3-4", "Ezekiel 5-6", "Ezekiel 7-8", "Ezekiel 9-10", "Ezekiel 11-12"]),
    (39, date(2026, 9, 21), ["Ezekiel 13-14", "Ezekiel 15-16", "Ezekiel 17-18", "Ezekiel 19-20", "Ezekiel 21-22"]),
    (40, date(2026, 9, 28), ["Ezekiel 23-24", "Ezekiel 25-26", "Ezekiel 27-28", "Ezekiel 29-30", "Ezekiel 31-32"]),
    (41, date(2026, 10, 5), ["Ezekiel 33-34", "Ezekiel 35-36", "Ezekiel 37-38", "Ezekiel 39-40", "Ezekiel 41-42"]),
    (42, date(2026, 10, 12), ["Ezekiel 43-44", "Ezekiel 45-46", "Ezekiel 47-48", "Mark 1-2", "Mark 3-4"]),
    (43, date(2026, 10, 19), ["Mark 5-6", "Mark 7-8", "Mark 9-10", "Mark 11-12", "Mark 13-14"]),
    (44, date(2026, 10, 26), ["Mark 15-16", "Daniel 1-2", "Daniel 3-4", "Daniel 5-6", "Daniel 7-8"]),
    (45, date(2026, 11, 2), ["Daniel 9-10", "Daniel 11-12", "Hosea 1-2", "Hosea 3-4", "Hosea 5-6"]),
    (46, date(2026, 11, 9), ["Hosea 7-8", "Hosea 9-10", "Hosea 11-12", "Hosea 13-14", "Joel 1-2"]),
    (47, date(2026, 11, 16), ["Joel 3; Amos 1", "Amos 2-3", "Amos 4-5", "Amos 6-7", "Amos 8-9"]),
    (48, date(2026, 11, 23), ["Galatians 1-2", "Galatians 3-4", "Galatians 5-6", "Obadiah 1; Jonah 1", "Jonah 2-3"]),
    (49, date(2026, 11, 30), ["Jonah 4; Micah 1", "Micah 2-3", "Micah 4-5", "Micah 6-7", "Nahum 1-2"]),
    (50, date(2026, 12, 7), ["Nahum 3; Habakkuk 1", "Habakkuk 2-3", "Zephaniah 1-2", "Zephaniah 3; Haggai 1", "Haggai 2; Zechariah 1"]),
    (51, date(2026, 12, 14), ["Zechariah 2-3", "Zechariah 4-5", "Zechariah 6-7", "Zechariah 8-9", "Zechariah 10-11"]),
    (52, date(2026, 12, 21), ["Zechariah 12-13", "Zechariah 14; Malachi 1", "Malachi 2-3", "Malachi 4; Song of Solomon 1", "Song of Solomon 2-3"]),
    (53, date(2026, 12, 28), ["Song of Solomon 4-5", "Song of Solomon 6-7", "Song of Solomon 8; Hebrews 1"]),
    # TCC 2027 plan (Jan - Jun). Week 0 shares its Monday with week 53 above: only Fri 1 Jan has a reading.
    (0, date(2026, 12, 28), [None, None, None, None, "Genesis 1-2"]),
    (1, date(2027, 1, 4), ["Genesis 3-4", "Genesis 5-6", "Genesis 7-8", "Genesis 9-10", "Genesis 11-12"]),
    (2, date(2027, 1, 11), ["Genesis 13-14", "Genesis 15-16", "Genesis 17-18", "Genesis 19-20", "Genesis 21-22"]),
    (3, date(2027, 1, 18), ["Genesis 23-24", "Genesis 25-26", "Genesis 27-28", "Genesis 29-30", "Genesis 31-32"]),
    (4, date(2027, 1, 25), ["Genesis 33-34", "Genesis 35-36", "Genesis 37-38", "Genesis 39-40", "Genesis 41-42"]),
    (5, date(2027, 2, 1), ["Genesis 43-44", "Genesis 45-46", "Genesis 47-48", "Genesis 49-50", "Proverbs 1-2"]),
    (6, date(2027, 2, 8), ["Acts 1-2", "Acts 3-4", "Acts 5-6", "Acts 7-8", "Acts 9-10"]),
    (7, date(2027, 2, 15), ["Acts 11-12", "Acts 13-14", "Acts 15-16", "Acts 17-18", "Acts 19-20"]),
    (8, date(2027, 2, 22), ["Acts 21-22", "Acts 23-24", "Acts 25-26", "Acts 27-28", "Exodus 1-2"]),
    (9, date(2027, 3, 1), ["Exodus 3-4", "Exodus 5-6", "Exodus 7-8", "Exodus 9-10", "Exodus 11-12"]),
    (10, date(2027, 3, 8), ["Exodus 13-14", "Exodus 15-16", "Exodus 17-18", "Exodus 19-20", "Exodus 21-22"]),
    (11, date(2027, 3, 15), ["Exodus 23-24", "Exodus 25-26", "Exodus 27-28", "Exodus 29-30", "Exodus 31-32"]),
    (12, date(2027, 3, 22), ["Exodus 33-34", "Exodus 35-36", "Exodus 37-38", "Exodus 39-40", "Proverbs 3-4"]),
    (13, date(2027, 3, 29), ["Leviticus 1-2", "Leviticus 3-4", "Leviticus 5-6", "Leviticus 7-8", "Leviticus 9-10"]),
    (14, date(2027, 4, 5), ["Leviticus 11-12", "Leviticus 13-14", "Leviticus 15-16", "Leviticus 17-18", "Leviticus 19-20"]),
    (15, date(2027, 4, 12), ["Leviticus 21-22", "Leviticus 23-24", "Leviticus 25-26", "Leviticus 27; Proverbs 5", "Proverbs 6-7"]),
    (16, date(2027, 4, 19), ["Hebrews 1-2", "Hebrews 3-4", "Hebrews 5-6", "Hebrews 7-8", "Hebrews 9-10"]),
    (17, date(2027, 4, 26), ["Hebrews 11-12", "Hebrews 13; Proverbs 8", "Numbers 1-2", "Numbers 3-4", "Numbers 5-6"]),
    (18, date(2027, 5, 3), ["Numbers 7-8", "Numbers 9-10", "Numbers 11-12", "Numbers 13-14", "Numbers 15-16"]),
    (19, date(2027, 5, 10), ["Numbers 17-18", "Numbers 19-20", "Numbers 21-22", "Numbers 23-24", "Numbers 25-26"]),
    (20, date(2027, 5, 17), ["Numbers 27-28", "Numbers 29-30", "Numbers 31-32", "Numbers 33-34", "Numbers 35-36"]),
    (21, date(2027, 5, 24), ["1 Corinthians 1-2", "1 Corinthians 3-4", "1 Corinthians 5-6", "1 Corinthians 7-8", "1 Corinthians 9-10"]),
    (22, date(2027, 5, 31), ["1 Corinthians 11-12", "1 Corinthians 13-14", "1 Corinthians 15-16", "Deuteronomy 1-2", "Deuteronomy 3-4"]),
    (23, date(2027, 6, 7), ["Deuteronomy 5-6", "Deuteronomy 7-8", "Deuteronomy 9-10", "Deuteronomy 11-12", "Deuteronomy 13-14"]),
    (24, date(2027, 6, 14), ["Deuteronomy 15-16", "Deuteronomy 17-18", "Deuteronomy 19-20", "Deuteronomy 21-22", "Deuteronomy 23-24"]),
    (25, date(2027, 6, 21), ["Deuteronomy 25-26", "Deuteronomy 27-28", "Deuteronomy 29-30", "Deuteronomy 31-32", "Deuteronomy 33-34"]),
]

# day -> (week no., reading)
DAYS: dict[date, tuple[int, str]] = {}
for _week_no, _monday, _readings in WEEKS:
    for _i, _ref in enumerate(_readings):
        _day = _monday + timedelta(days=_i)
        if not _ref:
            continue
        if _day in DAYS:
            raise ValueError(f"Two readings scheduled for {_day}")
        DAYS[_day] = (_week_no, _ref)

PLAN_START = min(DAYS)
PLAN_END = max(DAYS)


@dataclass
class Reading:
    kind: str  # "weekday" | "weekend" | "out_of_range"
    day: date
    week_no: int | None = None
    reference: str | None = None
    week_readings: list[str | None] = field(default_factory=list)  # Mon-Fri; None = no reading


def sgt_today(now: datetime | None = None) -> date:
    now = now or datetime.now(timezone.utc)
    return now.astimezone(SGT).date()


def reading_for(day: date) -> Reading:
    monday = day - timedelta(days=day.weekday())
    week = [DAYS.get(monday + timedelta(days=i)) for i in range(5)]
    week_readings = [entry[1] if entry else None for entry in week]
    if day.weekday() >= 5:
        scheduled = [entry for entry in week if entry]
        if not scheduled:
            return Reading("out_of_range", day)
        return Reading("weekend", day, scheduled[-1][0], week_readings=week_readings)
    if day not in DAYS:
        return Reading("out_of_range", day)
    week_no, reference = DAYS[day]
    return Reading("weekday", day, week_no, reference, week_readings)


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


def parse_ddmm(text: str, today: date) -> date:
    """Parse a strict DD/MM date.

    The plan spans two years, so the year is inferred: a date inside the plan wins,
    and among those (or if none) the one nearest to today.
    """
    raw = (text or "").strip()
    match = _DDMM.match(raw)
    if not match:
        raise DateParseError("format", raw)
    day, month = int(match.group(1)), int(match.group(2))
    candidates = []
    for year in (today.year - 1, today.year, today.year + 1):
        try:
            candidates.append(date(year, month, day))
        except ValueError:
            pass
    if not candidates:
        raise DateParseError("invalid", raw)
    in_plan = [d for d in candidates if PLAN_START <= d <= PLAN_END]
    return min(in_plan or candidates, key=lambda d: abs((d - today).days))
