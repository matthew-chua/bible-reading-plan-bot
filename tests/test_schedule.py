from datetime import date, datetime, timedelta, timezone

import pytest

from schedule import (
    PLAN_END,
    PLAN_START,
    WEEKS,
    DateParseError,
    biblegateway_bot_url,
    esv_url,
    parse_ddmm,
    reading_for,
    sgt_today,
)


def test_plan_shape():
    assert PLAN_START == date(2026, 6, 29)
    assert PLAN_END == date(2027, 6, 25)
    for _, monday, readings in WEEKS:
        assert monday.weekday() == 0
        assert len(readings) <= 5
    weeks_2026 = [w for w in WEEKS if w[0] >= 27]
    weeks_2027 = [w for w in WEEKS if w[0] <= 25]
    assert [no for no, _, _ in weeks_2026] == list(range(27, 54))
    assert [no for no, _, _ in weeks_2027] == list(range(0, 26))
    for no, monday, _ in weeks_2026:
        assert monday == date(2026, 6, 29) + timedelta(weeks=no - 27)
    for no, monday, _ in weeks_2027:
        assert monday == date(2027, 1, 4) + timedelta(weeks=no - 1)


@pytest.mark.parametrize(
    "day, week_no, reference",
    [
        (date(2026, 6, 29), 27, "Isaiah 45-46"),
        (date(2026, 7, 16), 29, "1 Thessalonians 5; Jeremiah 1"),
        (date(2026, 9, 14), 38, "Ezekiel 3-4"),
        (date(2026, 9, 16), 38, "Ezekiel 7-8"),
        (date(2026, 9, 18), 38, "Ezekiel 11-12"),
        (date(2026, 11, 26), 48, "Obadiah 1; Jonah 1"),
        (date(2026, 11, 27), 48, "Jonah 2-3"),
        (date(2026, 12, 30), 53, "Song of Solomon 8; Hebrews 1"),
        (date(2027, 1, 1), 0, "Genesis 1-2"),
        (date(2027, 1, 4), 1, "Genesis 3-4"),
        (date(2027, 2, 5), 5, "Proverbs 1-2"),
        (date(2027, 4, 15), 15, "Leviticus 27; Proverbs 5"),
        (date(2027, 4, 27), 17, "Hebrews 13; Proverbs 8"),
        (date(2027, 6, 3), 22, "Deuteronomy 1-2"),
        (date(2027, 6, 25), 25, "Deuteronomy 33-34"),
    ],
)
def test_weekday_readings(day, week_no, reference):
    r = reading_for(day)
    assert r.kind == "weekday"
    assert r.week_no == week_no
    assert r.reference == reference


@pytest.mark.parametrize("day", [date(2026, 9, 19), date(2026, 9, 20)])
def test_weekend(day):
    r = reading_for(day)
    assert r.kind == "weekend"
    assert r.week_no == 38
    assert r.week_readings[0] == "Ezekiel 3-4"


def test_new_year_week_merges_both_plans():
    # Mon-Wed 28-30 Dec finish the 2026 plan, Thu 31 Dec is free, Fri 1 Jan starts 2027.
    assert reading_for(date(2026, 12, 31)).kind == "out_of_range"
    r = reading_for(date(2027, 1, 2))
    assert r.kind == "weekend"
    assert r.week_no == 0
    assert r.week_readings == [
        "Song of Solomon 4-5",
        "Song of Solomon 6-7",
        "Song of Solomon 8; Hebrews 1",
        None,
        "Genesis 1-2",
    ]


@pytest.mark.parametrize(
    "day", [date(2026, 6, 28), date(2026, 12, 31), date(2027, 6, 28), date(2026, 1, 5), date(2027, 7, 3)]
)
def test_out_of_range(day):
    assert reading_for(day).kind == "out_of_range"


def test_sgt_today_rolls_over_at_sgt_midnight():
    assert sgt_today(datetime(2026, 9, 13, 16, 30, tzinfo=timezone.utc)) == date(2026, 9, 14)
    assert sgt_today(datetime(2026, 9, 13, 15, 59, tzinfo=timezone.utc)) == date(2026, 9, 13)


def test_esv_url():
    assert esv_url("Genesis 1-2") == "https://www.esv.org/Genesis+1-2/"
    assert esv_url("Joel 3; Amos 1") == "https://www.esv.org/Joel+3%3B+Amos+1/"


def test_biblegateway_bot_url():
    assert biblegateway_bot_url("1 Thessalonians 5; Jeremiah 1") == (
        "https://t.me/biblegatewaybot?text=%2FgetESV%201%20Thessalonians%205%3B%20Jeremiah%201"
    )


TODAY = date(2026, 12, 11)


@pytest.mark.parametrize("text, expected", [("16/09", date(2026, 9, 16)), ("3/7", date(2026, 7, 3)), (" 01/12 ", date(2026, 12, 1))])
def test_parse_ddmm_ok(text, expected):
    assert parse_ddmm(text, TODAY) == expected


@pytest.mark.parametrize(
    "text, today, expected",
    [
        ("05/01", date(2026, 12, 11), date(2027, 1, 5)),  # nearest, and in the plan
        ("20/06", date(2026, 12, 11), date(2027, 6, 20)),  # 20/06/2026 is nearer but before the plan
        ("03/07", date(2027, 6, 1), date(2026, 7, 3)),  # 03/07/2027 is nearer but after the plan
        ("28/06", date(2026, 12, 11), date(2026, 6, 28)),  # neither in the plan: nearest
        ("31/12", date(2027, 1, 2), date(2026, 12, 31)),
    ],
)
def test_parse_ddmm_infers_year(text, today, expected):
    assert parse_ddmm(text, today) == expected


@pytest.mark.parametrize("text", ["", "16 Sep", "2026-09-16", "16-09", "16/09/2026", "160/9", "abc"])
def test_parse_ddmm_bad_format(text):
    with pytest.raises(DateParseError) as exc:
        parse_ddmm(text, TODAY)
    assert exc.value.kind == "format"


@pytest.mark.parametrize("text", ["31/02", "00/05", "12/13", "29/02"])
def test_parse_ddmm_invalid_date(text):
    with pytest.raises(DateParseError) as exc:
        parse_ddmm(text, TODAY)
    assert exc.value.kind == "invalid"
