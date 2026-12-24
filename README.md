# TheStreamCatcher

A small script that automatically opens a Twitch streamer's channel in your browser as soon as they go live.

## Files

| File | Purpose |
|---|---|
| `twitch.py` | Polling version. Checks Twitch every 5 minutes until the streamer goes live, opens the stream, then exits. |
| `twitchsocket.py` | WebSocket version. Checks once at startup in case the streamer is already live, then subscribes to Twitch's `stream.online` event and opens the stream when Twitch sends the notification. |
| `twitch_auth.py` | Helper functions for getting, refreshing, saving and loading access tokens. Used by both scripts. |
| `example.env` | Template for your `.env` file, which holds the settings the scripts read. |

## Setup

1. Copy `example.env` to a new file named `.env` and fill in your values.
2. Run either `twitch.py` or `twitchsocket.py`.
3. On the first run, your browser opens a Twitch page. Approve the app to log in.

## Tokens

After the first successful login, your tokens are saved to `tokens.json` next to the scripts. Later runs reuse them and refresh them automatically, so you only need to log in again if the saved tokens stop working.

> **Keep `tokens.json` and `.env` private.** Anyone with your tokens can use the Twitch API as you. Both files are listed in `.gitignore` so they are never uploaded.