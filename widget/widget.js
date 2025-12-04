// widget/widget.js
(async function() {
    const openBtn = document.getElementById('ai-open-btn')
    const popup = document.getElementById('ai-popup')
    const closeBtn = document.getElementById('close-popup')
    const iframe = document.getElementById('tavus-iframe')
    const speakBtn = document.getElementById('speak-btn')
    const transcript = document.getElementById('transcript')
    let preconnected = false
    let sessionId = Math.random().toString(36).slice(2, 9)
    let ws

    function setPopup(open) {
        popup.setAttribute('aria-hidden', !open)
    }

    openBtn.addEventListener('click', async () => {
        setPopup(true)
        if (!preconnected) {
            await preconnectToLivekit()
            preconnected = true
        }
    })

    closeBtn?.addEventListener('click', () => setPopup(false))

    // open a websocket for control messages
    function openControlWS() {
        try {
            ws = new WebSocket((location.protocol === 'https:' ? 'wss' : 'ws') +
                '://' + location.host + '/ws/control/' + sessionId)
            ws.onmessage = (ev) => {
                try {
                    const d = JSON.parse(ev.data);
                    console.log('control', d)
                } catch (e) {}
            }
        } catch (e) {
            console.warn('ws failed', e)
        }
    }

    openControlWS()

    async function preconnectToLivekit() {
        // Request a token from backend
        const res = await fetch('/api/token')
        const j = await res.json()
        const token = j.token
        const room = j.room
        transcript.innerText = 'Preconnecting...'

        // Insert Tavus embed into iframe (Tavus integration)
        // Your Tavus widget URL or embed URL must be set in ENV or here.
        // Example: iframe.src = `https://tavus.ai/embed?apiKey=...&session=${sessionId}`
        iframe.src = 'about:blank' // <-- update with your Tavus embed URL

        // Use LiveKit client to connect silently (client-side) if you want 
        // browser-based mic/camera.
        // For immediate voice-only experiences you may rely on server-side agent 
        // + Tavus TTS.
        transcript.innerText = 'Ready — say "book appointment"'
    }

    // Navigation helpers exposed to worker commands
    window.__ai_widget_nav = {
        openPage: (url) => {
            // same-origin safety: only navigate if same origin
            try {
                if (new URL(url, location.href).origin === location.origin) {
                    location.href = url
                } else console.warn('blocked cross-origin openPage', url)
            } catch (e) {}
        },
        scrollToSelector: (selector) => {
            const el = document.querySelector(selector)
            if (el) el.scrollIntoView({
                behavior: 'smooth',
                block: 'center'
            })
        },
        highlightSelector: (selector) => {
            const el = document.querySelector(selector)
            if (!el) return
            const prev = el.style.boxShadow
            el.style.boxShadow = '0 0 0 4px rgba(255,200,0,0.24)'
            setTimeout(() => el.style.boxShadow = prev, 4000)
        },
        gotoCalendar: () => {
            const cal = document.querySelector('[data-calendar]')
            if (cal) cal.scrollIntoView({
                behavior: 'smooth',
                block: 'center'
            })
        },
        autofill: (fields) => {
            // fields: {selector: value}
            for (const s in fields) {
                try {
                    const el = document.querySelector(s)
                    if (el && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA')) {
                        el.value = fields[s]
                        el.dispatchEvent(new Event('input', {
                            bubbles: true
                        }))
                    }
                } catch (e) {
                    console.warn('autofill failed', e)
                }
            }
        }
    }

    // Attach speak button for local demo
    speakBtn.addEventListener('click', () => {
        transcript.innerText = 'Simulate: book appointment'
        // Simulate worker instructing UI to goto calendar and fill fields
        setTimeout(() => window.__ai_widget_nav.gotoCalendar(), 600)
    })
})()