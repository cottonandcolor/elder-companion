# Sunny - Elder Companion

> A warm, caring AI voice companion for elderly individuals living alone. Powered by Gemini Live API.

**Built for the [Gemini Live Agent Challenge](https://devpost.com/) hackathon.**

## What It Does

Sunny is a daily voice companion that chats naturally with elderly users and quietly monitors their wellbeing:

- **Daily Conversation** — Warm, patient chats about their day, interests, and memories
- **Mood Detection** — Recognizes happiness, loneliness, confusion, and sadness
- **Medication Reminders** — Gentle check-ins: "Have you taken your morning pills?"
- **Activity Encouragement** — Suggests walks, hobbies, and calling family
- **Memory Continuity** — Remembers what they share and brings it up naturally
- **Emergency Detection** — Recognizes falls, pain, or distress and alerts caregivers
- **Daily Wellness Summary** — Sends a report to family with mood, health concerns, and activity

## Architecture

```
Browser                                    Cloud Run
+---------------------+                   +---------------------------+
| Mic -> PCM 16kHz    |---WebSocket--->   | FastAPI WebSocket Server  |
| Warm companion UI   |                   |   |                       |
| Wellness dashboard  |<--WebSocket----   |   v                       |
| Audio playback      |                   | ADK Agent "Sunny"         |
+---------------------+                   |   |                       |
                                           |   v                       |
Family/Caregiver                           | Gemini Live API           |
+---------------------+                   | (gemini-live-2.5-flash-   |
| Daily wellness      |<---Firestore---   |  native-audio)            |
| report              |                   |                           |
+---------------------+                   | Firestore                 |
                                           +---------------------------+
```

## Tech Stack

| Technology | Usage |
|---|---|
| **Gemini Live API** | Real-time bidirectional voice conversation |
| **Google ADK** | Agent framework with tools for wellness tracking |
| **Cloud Run** | Backend hosting |
| **Firestore** | Wellness state and summary persistence |
| **FastAPI** | WebSocket bridge server |

## Local Setup

```bash
git clone <repo-url>
cd elder-companion
pip install -r requirements.txt

cp .env.example .env
# Edit .env with your GOOGLE_API_KEY

export $(cat .env | xargs)
uvicorn server.main:app --host 0.0.0.0 --port 8081
```

Open `http://localhost:8081` in your browser.

## Deploy to Google Cloud Run

```bash
export GOOGLE_CLOUD_PROJECT=your-project-id
./deploy.sh
```

## How to Use

1. **Enter your name** and optionally list medications and a caregiver contact
2. **Click "Talk to Sunny"** and grant microphone access
3. **Have a conversation** — Sunny will chat warmly, ask about your day, and gently check in
4. **Click "Say Goodbye"** to end the session and generate a wellness report

## Project Structure

```
elder-companion/
├── elder_companion/          # ADK agent
│   ├── agent.py              # "Sunny" agent definition
│   ├── prompts/              # Companion system instructions
│   └── tools/                # Wellness, reminder, memory, safety tools
├── server/                   # FastAPI backend
├── frontend/                 # Elderly-friendly web UI
├── tests/                    # Tool unit tests
├── Dockerfile
├── deploy.sh                 # Cloud Run deployment (IaC)
└── requirements.txt
```

## Google Cloud Services

- **Cloud Run** — Serverless backend hosting
- **Firestore** — Wellness data persistence
- **Secret Manager** — API key storage
