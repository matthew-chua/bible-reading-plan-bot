# TCC Bible Reading Bot

A Telegram bot for the **TCC Personal Bible Reading Plans**: 2026 (Jul – Dec) and 2027 (Jan – Jun).
Runs for free on Cloudflare Workers (Python).

| Command | What it does |
| --- | --- |
| `/today` | Today's reading (Singapore time), with a **Read on ESV.org** button and a **Get in BibleGateway Bot** button |
| `/date DD/MM` | Reading for a specific date, e.g. `/date 16/09` (only the `DD/MM` format is accepted) |
| `/start`, `/help` | Usage instructions |

The BibleGateway Bot button opens [@biblegatewaybot](https://t.me/biblegatewaybot) with
`/getESV <passage>` already typed in. The user taps send and that bot replies with the ESV text.
(Bots can't message other bots, so the user has to send it.)

Readings are Mon – Fri. On weekends the bot lists that week's readings so you can catch up.
The plan covers 29/06/2026 – 25/06/2027. Edit `WEEKS` in [src/schedule.py](src/schedule.py) to change it.
Since the plan spans two years, `/date DD/MM` picks the year that falls inside the plan (or, if both or neither do, the one nearest to today).

## Project layout

- `src/entry.py`: Worker webhook handler (Telegram → commands → replies)
- `src/schedule.py`: reading plan data, date lookup, `DD/MM` parsing, ESV.org / BibleGateway Bot links
- `src/messages.py`: reply text and buttons
- `scripts/local_poll.py`: forwards Telegram updates to a local Worker for testing
- `tests/`: pytest tests for the pure-Python logic

## Run the bot locally (no deploy, no public URL)

1. Install [uv](https://docs.astral.sh/uv/) and Node.js, then:

   ```bash
   uv sync
   ```

   ```bash
   npm install
   ```

2. Create a bot with [@BotFather](https://t.me/BotFather) (`/newbot`) and copy the token.
3. Copy `.dev.vars.example` to `.dev.vars` and fill in `TELEGRAM_BOT_TOKEN` and a random `WEBHOOK_SECRET`.
4. In one terminal, start the Worker:

   ```bash
   uv run pywrangler dev
   ```

5. In a second terminal, forward Telegram messages to it. This uses `getUpdates` polling, so the bot must have no webhook set (`curl "https://api.telegram.org/bot<TOKEN>/deleteWebhook"`):

   ```bash
   uv run python scripts/local_poll.py
   ```

6. Message your bot on Telegram, e.g. `/today` or `/date 16/09`.

## Deploy to Cloudflare Workers (free)

1. Log in:

   ```bash
   npx wrangler login
   ```

2. Deploy, then note the `https://tcc-bible-reading-bot.<you>.workers.dev` URL it prints:

   ```bash
   uv run pywrangler deploy
   ```

3. Set the secrets. `WEBHOOK_SECRET` can be any random string (letters, numbers, `_`, `-`):

   ```bash
   uv run pywrangler secret put TELEGRAM_BOT_TOKEN
   ```

   ```bash
   uv run pywrangler secret put WEBHOOK_SECRET
   ```

4. Point Telegram at the Worker:

   ```bash
   curl "https://api.telegram.org/bot<TOKEN>/setWebhook?url=<WORKER_URL>&secret_token=<WEBHOOK_SECRET>"
   ```

5. Set up the command menu (shows the `/date DD/MM` format as users type):

   ```bash
   curl -X POST "https://api.telegram.org/bot<TOKEN>/setMyCommands" \
     -H "Content-Type: application/json" \
     -d '{"commands":[{"command":"today","description":"Today'\''s reading"},{"command":"date","description":"Reading for a date: /date DD/MM (e.g. /date 16/09)"},{"command":"help","description":"How to use this bot"}]}'
   ```

## Development

```bash
uv run pytest
```

Check the logs of the deployed Worker:

```bash
npx wrangler tail
```
# bible-reading-plan-bot
