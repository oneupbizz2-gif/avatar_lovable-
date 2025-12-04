import os
import time
import jwt
import requests
from urllib.parse import urljoin

LIVEKIT_URL = os.getenv("LIVEKIT_URL", "https://livekit.your-host")

def create_livekit_token_for_room(api_key: str, api_secret: str, room: str,
                                  identity: str = "anonymous", ttl: int = 60):
    """Create an ephemeral JWT token for a participant. Uses LiveKit token grant format.
    Requires pyjwt (pip install pyjwt requests)
    """
    now = int(time.time())
    payload = {
        "jti": f"{identity}-{now}",
        "sub": api_key,
        "iss": api_key,
        "nbf": now,
        "exp": now + ttl,
        "room": room,
        "video": True,
        "audio": True,
        "name": identity,
    }
    token = jwt.encode(payload, api_secret, algorithm="HS256")
    if isinstance(token, bytes):
        token = token.decode()
    return token

def create_room_via_rest(room_name: str):
    """Create a room using LiveKit REST create-room API (if supported).
    This is optional: many LiveKit deployments auto-create rooms when joined.
    """
    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")
    base = os.getenv("LIVEKIT_REST_BASE", LIVEKIT_URL.rstrip("/") + "/v1/")
    url = urljoin(base, "rooms")
    headers = {"Authorization": f"Bearer {create_livekit_token_for_room(api_key, api_secret, room_name, 'server')}"}
    body = {"name": room_name}
    try:
        r = requests.post(url, json=body, headers=headers, timeout=5)
        return r.status_code, r.text
    except Exception as e:
        return 500, str(e)