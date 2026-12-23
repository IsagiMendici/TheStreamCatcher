import asyncio
import requests
import json
import webbrowser
import os
from twitch_auth import (
    getTokens, refreshAndSave, saveTokens, loadTokens
)

from websockets.asyncio.client import connect
from dotenv import load_dotenv

class TokenExpiredError(Exception):
    pass

def getBroadcasterID(CLIENT_ID, ACCESS_TOKEN, STREAMER_NAME):
    response = requests.get(
        "https://api.twitch.tv/helix/users",
        headers={
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Client-Id": CLIENT_ID,
        },
        params={
            "login": STREAMER_NAME
        },
    )
    if response.status_code != 200:
        return None
    data = response.json()
    return data["data"][0]["id"]

def sendSubscription(CLIENT_ID, ACCESS_TOKEN, SESSION_ID, BROADCASTER_ID):
    body = {
        "type": "stream.online",
        "version": "1",
        "condition": {
            "broadcaster_user_id": f"{BROADCASTER_ID}"
        },
        "transport": {
            "method": "websocket",
            "session_id": SESSION_ID
        }
    }
    response = requests.post(
        "https://api.twitch.tv/helix/eventsub/subscriptions",
        headers={
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Client-Id": CLIENT_ID,
            "Content-Type": "application/json"
        },
        json=body
    )
    if response.status_code == 401:
        raise TokenExpiredError()
    if response.status_code != 202:
        print(response.status_code)
        print(response.text)



async def main():
    load_dotenv()


    CLIENT_ID = os.getenv("CLIENT_ID")
    STREAMER_NAME = os.getenv("STREAMER_NAME")
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    TOKENS_PATH = os.path.join(SCRIPT_DIR, "tokens.json")
    tokens = None

    if os.path.exists(TOKENS_PATH):
        tokens = loadTokens(TOKENS_PATH)
    else:
        tokens = getTokens(CLIENT_ID)
        saveTokens(tokens, TOKENS_PATH)

    BROADCASTER_ID = getBroadcasterID(CLIENT_ID, tokens["access_token"], STREAMER_NAME)
    if BROADCASTER_ID is None:
        tokens = refreshAndSave(tokens, CLIENT_ID, TOKENS_PATH)
        BROADCASTER_ID = getBroadcasterID(CLIENT_ID, tokens["access_token"], STREAMER_NAME)

    async with connect("wss://eventsub.wss.twitch.tv/ws") as websocket:
        async for message in websocket:
            event = json.loads(message)
            sessionId = None
            match event["metadata"]["message_type"]:
                case "session_welcome":
                    SESSION_ID = event["payload"]["session"]["id"]
                    try:
                        sendSubscription(CLIENT_ID, tokens["access_token"], SESSION_ID, BROADCASTER_ID)
                    except TokenExpiredError:
                        tokens = refreshAndSave(tokens, CLIENT_ID, TOKENS_PATH)
                        sendSubscription(CLIENT_ID, tokens["access_token"], SESSION_ID, BROADCASTER_ID)
                case "notification":
                    webbrowser.open_new_tab(f"https://www.twitch.tv/{STREAMER_NAME}")


if __name__ == "__main__":
    asyncio.run(main())