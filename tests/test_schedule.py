from datetime import date, datetime, timezone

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
    assert PLAN_END == date(2026, 12, 30)
    assert len(WEEKS) == 27
    for monday, readings in WEEKS:
        assert monday.weekday() == 0
    assert all(len(r) == 5 for _, r in WEEKS[:-1])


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


@pytest.mark.parametrize(
    "day", [date(2026, 6, 28), date(2026, 12, 31), date(2027, 1, 1), date(2026, 1, 5)]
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


@pytest.mark.parametrize("text, expected", [("16/09", date(2026, 9, 16)), ("3/7", date(2026, 7, 3)), (" 01/12 ", date(2026, 12, 1))])
def test_parse_ddmm_ok(text, expected):
    assert parse_ddmm(text) == expected


@pytest.mark.parametrize("text", ["", "16 Sep", "2026-09-16", "16-09", "16/09/2026", "160/9", "abc"])
def test_parse_ddmm_bad_format(text):
    with pytest.raises(DateParseError) as exc:
        parse_ddmm(text)
    assert exc.value.kind == "format"


@pytest.mark.parametrize("text", ["31/02", "00/05", "12/13"])
def test_parse_ddmm_invalid_date(text):
    with pytest.raises(DateParseError) as exc:
        parse_ddmm(text)
    assert exc.value.kind == "invalid"
