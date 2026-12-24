import webbrowser
import requests
import time
import json
import os

def getTokens(CLIENT_ID):
    """ Return a struct containing a twitch user access token and 
    a refresh token
    
    Keyword arguments:
    CLIENT_ID - the client id of the twitch-registered app
    """
    # Get the verification URI so the user can approve access
    response = requests.post(
        'https://id.twitch.tv/oauth2/device',
        data={
            "client_id": CLIENT_ID,
            "scopes": ""
        }
    )
    verification_uri = response.json()["verification_uri"]
    device_code = response.json()["device_code"]
    # send the user to the verification screen
    webbrowser.open(verification_uri)

    # wait for verirication
    while(True):
        response = requests.post(
            'https://id.twitch.tv/oauth2/token',
            data={
                "client_id": CLIENT_ID,
                "scopes": "",
                "device_code": device_code,
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code"
            }
        )
        # access given successfully
        if response.status_code == 200:
            return {
                "access_token": response.json()["access_token"],
                "refresh_token": response.json()["refresh_token"]
            }
        # Error occured or access denied
        if response.status_code == 400 and response.json()["message"] != "authorization_pending":
            print("Login failed, please try again")
            print(response.text)
            exit()
        time.sleep(20)

def refreshTokens(REFRESH_TOKEN, CLIENT_ID):
    """ Return an updated struct of tokens after the access
    token has expired using the refresh token
    
    Keyword arguments:
    REFRESH_TOKEN - one-time-use refresh token handed out by twitch
    CLIENT_ID - the client id of the twitch-registered app
    """
    response = requests.post(
        "https://id.twitch.tv/oauth2/token",
        headers={
            "Content-Type": "application/x-www-form-urlencoded"
        },
        data={
            "client_id": CLIENT_ID,
            "grant_type": "refresh_token",
            "refresh_token": REFRESH_TOKEN
        }
    )
    if response.status_code == 200:
        return {
            "access_token": response.json()["access_token"],
            "refresh_token": response.json()["refresh_token"]
        }
    else:
        # In case of an error, no tokens are returned
        return None

def getStreams(ACCESS_TOKEN, CLIENT_ID, STREAMER_NAME):
    """ Return a response containing the list of active streams of
     a given streamer
    
    Keywork arguments:
    ACCESS_TOKEN - user-access token given out by twitch
    CLIENT_ID - the client id of the twitch-registered app
    STREAMER_NAME - Channel name of the streamer
    """
    payload = {"user_login" : STREAMER_NAME, "type" : "live"}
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

def saveTokens(tokens, TOKENS_PATH):
    """Saves the tokens in a json file at TOKENS_PATH
    
    Keyword arguments:
    tokens - dictionary containing an access token and a refresh token
    TOKEN_PATH - absolute path where the tokens will be saved
    """
    with open(TOKENS_PATH, "w") as file:
        json.dump(tokens, file)

def loadTokens(TOKENS_PATH):
    """Loads the tokens from a json file at TOKENS_PATH

    Keyword arguments:
    TOKEN_PATH - absolute path where the tokens will be loaded from
    """
    if os.path.exists(TOKENS_PATH):
        with open(TOKENS_PATH, "r") as file:
            return json.load(file)
    else:
        raise FileNotFoundError


def refreshAndSave(tokens, CLIENT_ID, TOKENS_PATH):
    """Refreshes the tokens and saves them in a json file at TOKENS_PATH
    
    Keyword arguments:
    tokens - dictionary containing an access token and a refresh token
    CLIENT_ID - the client id of the twitch-registered app
    TOKENS_PATH - absolute path where the refreshed tokens will be saved at
    """
    tokens = refreshTokens(tokens["refresh_token"], CLIENT_ID)
    if tokens is None:
        tokens = getTokens(CLIENT_ID)
    saveTokens(tokens, TOKENS_PATH)
    return tokens