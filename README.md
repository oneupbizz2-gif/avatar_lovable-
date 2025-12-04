# ai-avatar-ui-mode

One-stop repo for an always-on AI Avatar assistant widget (UI-only booking mode, Tavus avatar + LiveKit for audio). Contains:
- backend/ — FastAPI server (tokens, link crawling, static widget files, websocket for control)
- worker/ — LiveKit agent: pre-warm rooms & manage agent participant tokens
- widget/ — Frontend floating bubble widget (HTML/CSS/JS)
- render.yaml, Procfile, README.md

This document contains full example code and deployment instructions. Replace ENV values with your keys (LiveKit, TAVUS, OPENAI) before deploying.

## Project Structure

```
ai-avatar-ui-mode/
  backend/
    app/
      main.py
      livekit_utils.py
      crawler.py
      static/  # widget files served here
  worker/
    agent.py
    livekit_utils_local.py
  widget/
    index.html
    widget.js
    widget.css
  render.yaml
  Procfile
  README.md
```

## Components

### 1. Backend — FastAPI

The backend is built with FastAPI and provides several key functionalities:

- Token generation for LiveKit connections
- Link crawling for website navigation
- Static file serving for the widget
- WebSocket control endpoint

### 2. Worker — LiveKit Agent

The worker is responsible for:

- Ensuring the pre-warmed room exists
- Creating cached agent tokens with longer TTL
- Optionally connecting a headless agent to LiveKit

### 3. Widget — Frontend Files

The frontend widget consists of:

- A floating bubble button
- A popup with an iframe for the Tavus avatar
- Controls for interaction

## Setup Instructions

1. Install dependencies:
   ```bash
   # For backend
   pip install -r backend/requirements.txt
   
   # For worker
   pip install -r worker/requirements.txt
   ```

2. Set environment variables:
   - `LIVEKIT_API_KEY`
   - `LIVEKIT_API_SECRET`
   - `LIVEKIT_URL` (optional)
   - `TAVUS_API_KEY` (for Tavus embed)
   - `PREWARM_ROOM` (optional)

3. Run the services:
   ```bash
   # Run backend
   uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
   
   # Run worker
   python worker/agent.py
   ```

## Deployment

The project includes configuration files for Render deployment:

- `render.yaml` for defining services
- `Procfile` for Heroku-style deployment

## HTML Embed Snippet

To embed the widget in any website, use the following snippet:

```html
<!-- AI Avatar widget embed -->
<script>
(function(){
  const s = document.createElement('script')
  s.src='https://YOUR-BACKEND-DOMAIN/widget_static/widget.js'
  s.defer=true
  document.head.appendChild(s)
  const link = document.createElement('link')
  link.rel='stylesheet'
  link.href='https://YOUR-BACKEND-DOMAIN/widget_static/widget.css'
  document.head.appendChild(link)
  const div = document.createElement('div')
  div.innerHTML='<div id="ai-widget-root-placeholder"></div>'
  document.body.appendChild(div)
})();
</script>
<link rel="prefetch" href="https://YOUR-BACKEND-DOMAIN/widget_static/index.html">
```

Replace `YOUR-BACKEND-DOMAIN` with your actual domain.

## Data Calendar Integration

To integrate with a calendar, add the `data-calendar` attribute to your calendar container:

```html
<div data-calendar="true">
  <!-- your calendar UI: slots, buttons, inputs -->
</div>
```

Or on a specific element:

```html
<section id="booking" data-calendar>
  ...
</section>
```