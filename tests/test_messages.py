from datetime import date

from messages import DATE_FORMAT_PROMPT, HELP_TEXT, invalid_date_text, parse_command, reading_message
from schedule import reading_for


def test_parse_command():
    assert parse_command("/today") == ("/today", "")
    assert parse_command("/date 16/09") == ("/date", "16/09")
    assert parse_command("/DATE@TccBot   3/7 ") == ("/date", "3/7")
    assert parse_command("/date 16 Sep") == ("/date", "16 Sep")


def test_help_and_prompt_show_date_format():
    assert "/date DD/MM" in HELP_TEXT
    assert "/date 16/09" in HELP_TEXT
    assert "DD/MM" in DATE_FORMAT_PROMPT and "/date 16/09" in DATE_FORMAT_PROMPT
    assert "31/02" in invalid_date_text("31/02")
    assert "&lt;b&gt;" in invalid_date_text("<b>")


def test_weekday_message_has_esv_and_bot_buttons():
    text, markup = reading_message(reading_for(date(2026, 9, 14)))
    assert "Mon 14 Sep 2026" in text and "Week 38" in text
    assert "<b>Ezekiel 3-4</b>" in text
    assert "<code>/getESV Ezekiel 3-4</code>" in text
    buttons = [row[0] for row in markup["inline_keyboard"]]
    assert buttons[0]["url"].startswith("https://www.esv.org/")
    assert buttons[1]["url"] == "https://t.me/biblegatewaybot?text=%2FgetESV%20Ezekiel%203-4"


def test_weekend_message_lists_week():
    text, markup = reading_message(reading_for(date(2026, 9, 19)))
    assert markup is None
    assert "catch up" in text
    assert "Mon: <b>Ezekiel 3-4</b>" in text and "Fri: <b>Ezekiel 11-12</b>" in text
    assert text.count("t.me/biblegatewaybot") == 5


def test_new_year_weekend_message_skips_free_day():
    text, markup = reading_message(reading_for(date(2027, 1, 2)))
    assert markup is None
    assert "Week 0" in text
    assert "Wed: <b>Song of Solomon 8; Hebrews 1</b>" in text and "Fri: <b>Genesis 1-2</b>" in text
    assert "Thu:" not in text
    assert text.count("t.me/biblegatewaybot") == 4


def test_2027_weekday_message():
    text, _ = reading_message(reading_for(date(2027, 4, 15)))
    assert "Thu 15 Apr 2027" in text and "Week 15" in text
    assert "<b>Leviticus 27; Proverbs 5</b>" in text


def test_out_of_range_message():
    text, markup = reading_message(reading_for(date(2026, 12, 31)))
    assert markup is None
    assert "No reading is scheduled" in text and "Week" not in text
    assert "29/06/2026 – 25/06/2027" in text
