import os
import time
import jwt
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