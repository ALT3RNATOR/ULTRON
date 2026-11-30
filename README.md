# ULTRON — Prototype 2

A local-first AI voice assistant dashboard combining Gemini chat, Kokoro speech, live system stats, and an interactive WebGL particle field.

![ULTRON dashboard snapshot](docs/dashboard-snapshot.png)

## Features

- Text chat with Google Gemini and voice input with speech recognition.
- Kokoro text-to-speech with automatic CUDA selection when a compatible NVIDIA GPU is available; CPU fallback is supported.
- Adjustable Kokoro voice and sound controls in the dashboard Settings panel: speed, pitch, metallic tone, modulation, saturation, brightness, and output level.
- Live CPU, GPU, and RAM usage display.
- Interactive particle simulation that responds to pointer movement and speech.
- Local API key and voice configuration storage in `.env`.

## Requirementshdfgjfgdjf

- Windows 10 or 11
- Python 3.11 or newer
- Node.js 20 or newer
- A Gemini API key
- An NVIDIA GPU for CUDA speech generation (optional; Kokoro falls back to CPU)

## Setup

Open PowerShell in the `PROTOTYPE_2` project folder.

1. Create your local environment file and add your Gemini API key:

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```

   Replace `your_gemini_api_key_here` with your key. Keep `.env` private; it is excluded from Git.

2. Install the Python and frontend dependencies and build the dashboard:

   ```powershell
   .\setup.ps1
   ```

3. Start ULTRON:

   ```powershell
   .\run.ps1
   ```

4. Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

The first voice or chat request initializes Kokoro and the audio devices. The CUDA PyTorch wheel and Kokoro model can take time to download the first time.

## Using the dashboard

- Type a message and press **Enter** to chat. Use **Shift+Enter** for a new line.
- Select the microphone button to start or stop voice input.
- Open the three-line menu in the top-right corner for **Settings**, **About**, and **Download**.
- Save voice adjustments in **Settings**; they are written to `.env` and apply to the active assistant.
- **End chat** clears the current conversation and resumes listening. The power button shuts down ULTRON.

To stop the server from its terminal, press **Ctrl+C**. To stop it from another PowerShell window in this folder, run:

```powershell
.\stop.ps1
```

## GPU notes

Kokoro neural speech generation runs on CUDA when PyTorch detects a compatible GPU. Voice effects after synthesis run on the CPU. The particle field uses WebGL in the browser and may use the GPU independently of speech generation.

## Project layout

```text
backend/                 FastAPI and WebSocket server
frontend/                Dashboard source and particle simulation
docs/                    Dashboard screenshot
voice_assistant.py       Gemini, microphone, Kokoro, and audio pipeline
requirements.txt         Python dependencies and CUDA PyTorch build
setup.ps1                Environment setup and frontend build
run.ps1                  Start the dashboard server
stop.ps1                 Stop the server on port 8000
```

## API key handling

The dashboard saves a Gemini key to the local `.env` file. The settings endpoint only accepts same-origin requests from the local machine and never returns the saved key. Do not commit or share `.env`.

