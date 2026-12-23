import webbrowser
import requests
import os
import time
from twitch_auth import (
    getTokens, refreshTokens, saveTokens, loadTokens
)

from dotenv import load_dotenv

def getStreams(ACCESS_TOKEN, CLIENT_ID):
    try: 
        return requests.get(
                    "https://api.twitch.tv/helix/streams",
                    headers={
                        "Authorization": f"Bearer {ACCESS_TOKEN}",
                        "Client-Id": CLIENT_ID,
                    },
                    params=payload
                )
    except requests.RequestException:
        return None

load_dotenv()

CLIENT_ID = os.getenv('CLIENT_ID')
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOKENS_PATH = os.path.join(SCRIPT_DIR, "tokens.json")
tokens = None

if os.path.exists(TOKENS_PATH):
    tokens = loadTokens(TOKENS_PATH)
else:
    tokens = getTokens(CLIENT_ID)
    saveTokens(tokens, TOKENS_PATH)

STREAMER_NAME = os.getenv("STREAMER_NAME")

payload = {"user_login" : STREAMER_NAME, "type" : "live"}

while(True):
    # Get the streams of a specific streamer
    response = getStreams(tokens["access_token"], CLIENT_ID)

    if(response is not None):
        # If the access token expires, renew it
        if response.status_code == 401:
            tokens = refreshTokens(tokens["refresh_token"], CLIENT_ID)
            if tokens is None:
                tokens = getTokens(CLIENT_ID)
            saveTokens(tokens, TOKENS_PATH)
            response = getStreams(tokens["access_token"], CLIENT_ID)
    
        data = response.json()
        # If the streamer has at least 1 live stream, open it
        if(len(data["data"]) > 0):
            webbrowser.open_new_tab(f"https://www.twitch.tv/{STREAMER_NAME}")
            break
    # Wait for 5 minutes before trying again
    time.sleep(300)