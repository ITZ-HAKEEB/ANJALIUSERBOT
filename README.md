# ROSHNI USERBOT

Telegram user-account assistant with owner-only DM commands, Gemini replies when addressed, MongoDB conversation history, Unicode-aware account-name matching, and opt-in group tagging.

## Important scope notice

This repository version implements:
- Owner-only `/help` and control commands in the userbot's private DM.
- `/ai on|off`, `/setname`, `/ping`, `/stats`, `/clear`, `/vc`.
- AI replies when users reply to the account, mention it, or address it by its current/custom name.
- MongoDB history (optional at runtime, but required for persistent memory and opt-in tagging).
- `/tagme` and `/untagme` consent, plus owner `/tag` for opted-in users only.
- Heroku worker and Docker deployment files.

**Not implemented in this release:** automatic Voice Chat joining, VC participant join/leave event handling, receiving live participant audio, speech-to-text, or posting through Telegram's dedicated Voice Chat message panel. `/vc` reports this limitation honestly. Do not treat this build as a completed voice-enabled assistant. Those features require a compatible maintained call engine and end-to-end testing against the target Telegram groups. Audio processing must be disclosed to participants and enabled only with appropriate consent.

## Config Vars

Set `API_ID`, `API_HASH`, `SESSION_STRING`, `OWNER_ID`, `GEMINI_API_KEY`, and `MONGO_URL`. Keep session strings and API keys private.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

Fill `.env` with real credentials first. Generate a user session only for your own account and protect it like a password.

## Heroku

Create an app, set the Config Vars, connect this GitHub repository, and deploy. The `Procfile` starts a single `worker` dyno. Scale exactly one worker to avoid duplicate Telegram sessions:
```bash
heroku ps:scale worker=1 -a YOUR_APP_NAME
heroku logs --tail -a YOUR_APP_NAME
```

For Docker-based deployment, use the Container Registry flow with `heroku.yml`. Do not try to run both buildpack and container deployments simultaneously.

## Owner DM commands

Send these to the account's own private chat:
- `/help`, `/start`, `/ping`, `/stats`
- `/ai on`, `/ai off` (in the current group)
- `/setname Alias`
- `/clear`
- `/vc`

Group consent commands:
- `/tagme` - opt in to occasional friendly roll-call mentions
- `/untagme` - opt out
- Owner `/tag` - mention only opted-in users, capped at 20 per run.

## Limitations

Telegram may restrict user-account automation or flood repeated messages. Use one dyno, keep tag volume low, respect group rules, and stop the app if Telegram reports flood waits or account restrictions. No software can promise zero errors across Telegram, Heroku, third-party APIs, or changing dependencies.
