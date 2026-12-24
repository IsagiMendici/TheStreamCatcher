import webbrowser
import requests
import os
import time
from twitch_auth import (
    getTokens, refreshTokens, saveTokens, loadTokens, getStreams
)

from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv('CLIENT_ID')
# Get the path to the directory of the script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Create the path for the json where tokens will be saved
TOKENS_PATH = os.path.join(SCRIPT_DIR, "tokens.json")
tokens = None

try:
    tokens = loadTokens(TOKENS_PATH)
except FileNotFoundError:
    tokens = getTokens(CLIENT_ID)
    saveTokens(tokens, TOKENS_PATH)

STREAMER_NAME = os.getenv("STREAMER_NAME")

while(True):
    # Get the streams of a specific streamer
    response = getStreams(tokens["access_token"], CLIENT_ID, STREAMER_NAME)

    if(response is not None):
        # If the access token expires, renew it
        if response.status_code == 401:
            tokens = refreshTokens(tokens["refresh_token"], CLIENT_ID)
            if tokens is None:
                tokens = getTokens(CLIENT_ID)
            saveTokens(tokens, TOKENS_PATH)
            response = getStreams(tokens["access_token"], CLIENT_ID, STREAMER_NAME)
    
        data = response.json()
        # If the streamer has at least 1 live stream, open it
        if(len(data["data"]) > 0):
            webbrowser.open_new_tab(f"https://www.twitch.tv/{STREAMER_NAME}")
            break
    # Wait for 5 minutes before trying again
    time.sleep(300)