import asyncio
import requests
import json
import webbrowser
import os
from twitch_auth import (
    getTokens, refreshAndSave, saveTokens, loadTokens, getStreams
)

from websockets.asyncio.client import connect
from dotenv import load_dotenv

class TokenExpiredError(Exception):
    pass

def getBroadcasterID(CLIENT_ID, ACCESS_TOKEN, STREAMER_NAME):
    """Returns the ID of the broadcaster given the channel name
    
    Keyword arguments:
    CLIENT_ID - the client id of the twitch-registered app
    ACCESS_TOKEN - user-access token given out by twitch
    STREAMER_NAME - Channel name of the streamer
    """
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
    """ Subscribes to the online streames of a broadcaster id
    
    Keyword arguments:
    CLIENT_ID - the client id of the twitch-registered app
    ACCESS_TOKEN - user-access token given out by twitch
    SESSION_ID - ID of the websocket session
    """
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

    # Check if tokens already exist
    try:
        tokens = loadTokens(TOKENS_PATH)
    except FileNotFoundError:
        tokens = getTokens(CLIENT_ID)
        saveTokens(tokens, TOKENS_PATH)

    BROADCASTER_ID = getBroadcasterID(CLIENT_ID, tokens["access_token"], STREAMER_NAME)
    if BROADCASTER_ID is None:
        tokens = refreshAndSave(tokens, CLIENT_ID, TOKENS_PATH)
        BROADCASTER_ID = getBroadcasterID(CLIENT_ID, tokens["access_token"], STREAMER_NAME)

    # Get the streams of a specific streamer
    response = getStreams(tokens["access_token"], CLIENT_ID, STREAMER_NAME)

    if(response is not None):
        # If the access token expires, renew it
        if response.status_code == 401:
            tokens = refreshAndSave(tokens, CLIENT_ID, TOKENS_PATH)
            response = getStreams(tokens["access_token"], CLIENT_ID, STREAMER_NAME)
    
        data = response.json()
        # If the streamer has at least 1 live stream, open it
        if(len(data["data"]) > 0):
            webbrowser.open_new_tab(f"https://www.twitch.tv/{STREAMER_NAME}")

    async with connect("wss://eventsub.wss.twitch.tv/ws") as websocket:
        async for message in websocket:
            event = json.loads(message)
            SESSION_ID = None
            match event["metadata"]["message_type"]:
                case "session_welcome":
                    SESSION_ID = event["payload"]["session"]["id"]
                    try:
                        sendSubscription(CLIENT_ID, tokens["access_token"], SESSION_ID, BROADCASTER_ID)
                    except TokenExpiredError:
                        # Refresh tokens if expired
                        tokens = refreshAndSave(tokens, CLIENT_ID, TOKENS_PATH)
                        sendSubscription(CLIENT_ID, tokens["access_token"], SESSION_ID, BROADCASTER_ID)
                case "notification":
                    # Open the stream
                    webbrowser.open_new_tab(f"https://www.twitch.tv/{STREAMER_NAME}")


if __name__ == "__main__":
    asyncio.run(main())