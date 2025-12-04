import os
import time
import asyncio
import logging
import json
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
from livekit_utils_local import create_livekit_token_for_room

# This worker uses a tiny HTTP server to provide the prewarmed token to backend when requested.
# On Render, run this worker as a separate service and call its /prewarm endpoint.

PREWARM_ROOM = os.getenv('PREWARM_ROOM', 'ai-avatar-prewarm')
CACHE = {'token': None, 'expires_at': 0}

def prewarm_cycle():
    api_key = os.getenv('LIVEKIT_API_KEY')
    api_secret = os.getenv('LIVEKIT_API_SECRET')
    while True:
        now = int(time.time())
        if CACHE['expires_at'] - now < 20:
            # regen token (use longer ttl for server-agent)
            token = create_livekit_token_for_room(
                api_key, api_secret, PREWARM_ROOM, identity='agent', ttl=3600)
            CACHE['token'] = token
            CACHE['expires_at'] = now + 3500
            logging.info('Regenerated prewarm token')
        time.sleep(10)

class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/prewarm':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(
                json.dumps({
                    'token': CACHE['token'],
                    'room': PREWARM_ROOM
                }).encode())
        else:
            self.send_response(404)
            self.end_headers()

def run_server():
    server = HTTPServer(('0.0.0.0', 3001), SimpleHandler)
    server.serve_forever()

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    t = Thread(target=prewarm_cycle, daemon=True)
    t.start()
    run_server()