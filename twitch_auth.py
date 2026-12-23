import webbrowser
import requests
import time
import time
import json

def getTokens(CLIENT_ID):
    response = requests.post(
        'https://id.twitch.tv/oauth2/device',
        data={
            "client_id": CLIENT_ID,
            "scopes": ""
        }
    )
    verification_uri = response.json()["verification_uri"]
    device_code = response.json()["device_code"]
    expiration_time = response.json()["expires_in"]
    webbrowser.open(verification_uri)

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
        if response.status_code == 200:
            return {
                "access_token": response.json()["access_token"],
                "refresh_token": response.json()["refresh_token"]
            }
        if response.status_code == 400 and response.json()["message"] != "authorization_pending":
            print("Login failed, please try again")
            exit()
        time.sleep(3)

def refreshTokens(REFRESH_TOKEN, CLIENT_ID):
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
        return None

def saveTokens(tokens, TOKENS_PATH):
    with open(TOKENS_PATH, "w") as file:
        json.dump(tokens, file)

def loadTokens(TOKENS_PATH):
    with open(TOKENS_PATH, "r") as file:
        return json.load(file)

def refreshAndSave(tokens, CLIENT_ID, TOKENS_PATH):
    tokens = refreshTokens(tokens["refresh_token"], CLIENT_ID)
    if tokens is None:
        tokens = getTokens(CLIENT_ID)
    saveTokens(tokens, TOKENS_PATH)
    return tokens