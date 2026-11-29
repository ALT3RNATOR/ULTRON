# ULTRON

## Complete AI Voice Assistant + Interactive Holographic Dashboard

You are an expert full-stack developer, Python engineer, WebGL developer, and UI/UX designer.

Your task is to build a complete, fully functional, locally hosted AI voice assistant named **ULTRON**, using the supplied finalized UI reference image and the existing Python voice assistant code.

This is not just a frontend mockup. Build the actual application, integrate the existing Python voice engine, implement real-time system monitoring, connect Gemini AI, implement microphone input and speech playback, and create an advanced interactive particle visualization.

**Do not stop after generating the code. Install the required dependencies, launch the application locally, test its functionality, troubleshoot errors, and leave it running.**

---

# 1. PROJECT CONFIGURATION

**Project name:** ULTRON

**Version:** Prototype 2.0

**Working directory:**
`B:\MTech\Codes\ULTRON\PROTOTYPE_2`

**Local application URL:**
`http://127.0.0.1:8000`

**Operating system:** Windows 11

**Development environment:** Python + Node.js

## Supplied reference materials

Two important materials are provided:

1. **Finalized ULTRON UI reference image:** Use this as the primary visual reference. Recreate its overall layout, proportions, typography, colors, particle arrangement and visual hierarchy as closely as possible.
2. **Existing Python ULTRON voice assistant:** Use this as the source of truth for the existing voice-processing functionality.

Do not replace the supplied Python implementation with a different AI or TTS architecture.

The original AXON recreation brief is also available as a technical reference for WebGL particle rendering, cursor interaction, fluid simulation and GPU rendering techniques.

However, do not recreate the original AXON website or its video cards, tag chips or branding. Only reuse relevant rendering techniques.

---

# 2. TECHNOLOGY STACK

Use the following architecture.

### Backend

- Python 3.10-compatible environment for the existing TensorFlow-independent voice stack, subject to installed package compatibility.
- FastAPI
- Uvicorn
- WebSockets
- Google Gemini API
- Kokoro TTS
- PyTorch
- Librosa
- NumPy
- SciPy
- SoundDevice
- SpeechRecognition
- SoundFile
- python-dotenv
- psutil
- pynvml (or NVIDIA Management Library-compatible monitoring)
- Threading and asynchronous task management

### Frontend

- HTML5
- CSS3
- JavaScript ES6+
- Three.js
- WebGL 2.0
- GLSL shaders
- Canvas API
- WebSocket client

Use Vite for frontend development and bundling.

Use Three.js for the central particle simulation. Do not use a static image as the main visual.

### Application architecture

Separate the application into three major components:

1. Python backend — AI, voice, microphone, system monitoring.
2. Web frontend — dashboard, chat, controls and visualization.
3. WebSocket communication layer — real-time synchronization between backend and frontend.

The backend must remain responsible for all sensitive operations, including API key access, microphone processing and audio generation.

---

# 3. VISUAL DESIGN — RECREATE THE FINALIZED REFERENCE

The entire interface must closely resemble the supplied final screenshot.

The visual identity should be:

**Minimalist futuristic holographic interface × ULTRON robotic intelligence × cinematic particle simulation.**

### Overall appearance

- Full-screen application.
- Pure black background (#000000).
- Red, crimson and white visual palette.
- Minimalist technical typography.
- No conventional website navigation.
- No unnecessary buttons or decorative cards.
- No rounded rectangular panels.
- No visible borders around the system monitor or conversation area.
- No traditional dashboard grid.
- No unnecessary backgrounds behind text.
- No scrolling of the main application viewport.

The interface should feel like an advanced holographic computer system rather than an ordinary website.

### Color palette

Use consistent CSS variables:

```css
:root {
    --background: #000000;
    --primary-red: #ff101c;
    --deep-red: #8b0000;
    --crimson: #dc143c;
    --white: #f5f5f5;
    --muted-white: #b8b8b8;
    --dim-white: #666666;
    --particle-red: #ff2028;
    --particle-white: #ffffff;
}
```

Use red for headings, highlighted values, indicators and active states.

Use white for primary content, particle highlights and important visual details.

Use muted grey for secondary information.

Avoid excessive red glow. Reserve strong glow for the robotic head, active microphone, waveform and important status indicators.

### Typography

Use a monospace font stack:

```css
font-family:
    "SF Mono",
    "Cascadia Code",
    "Consolas",
    "Liberation Mono",
    monospace;
```

Use uppercase labels, compact typography, controlled letter spacing and consistent line heights.

---

# 4. PAGE LAYOUT

The application must fill the entire browser viewport.

Use a fixed, full-screen layout with three main visual zones.

## A. LEFT SECTION — SYSTEM MONITOR

Position the system monitor in the left portion of the screen.

Do not use bordered cards or boxed containers.

Display the following:

```text
[ SYSTEM ]

REAL-TIME SYSTEM MONITOR_

CPU     [ Processor name ]          XX%

GPU     [ Graphics card name ]      XX%

RAM     [ Used / Total memory ]     XX%

[ INFO ]

SYSTEMS OPERATIONAL.
ALL MODULES ONLINE.
_
```

### CPU monitoring

Use `psutil` to retrieve:

- CPU utilization percentage.
- CPU model name.
- CPU core count.
- CPU frequency, where available.

Show a small animated particle-style CPU usage graph.

### GPU monitoring

Use NVIDIA Management Library or another reliable NVIDIA monitoring method.

Retrieve:

- GPU model.
- GPU utilization.
- Dedicated GPU memory usage.
- GPU memory capacity.
- GPU temperature, when available.

Support NVIDIA RTX GPUs.

If NVIDIA monitoring is unavailable, show a graceful unavailable status rather than crashing.

### RAM monitoring

Use `psutil.virtual_memory()`.

Display:

- Used RAM.
- Total RAM.
- RAM utilization percentage.

Create a minimal horizontal particle-based usage indicator.

### Graphs

The CPU and GPU graphs must update in real time.

Use small red-and-white waveform or particle-based graphs.

Avoid conventional large chart components.

Refresh system statistics approximately every 1 second.

IMPORTANT: Do not hardcode the hardware specifications or percentages shown in the reference image. Detect the actual hardware dynamically.

---

## B. CENTRE SECTION — ULTRON PARTICLE HEAD

This is the most important part of the entire application.

The central visual must be an animated, highly detailed, holographic robotic head constructed entirely from particles.

The supplied reference image defines its overall appearance.

Do not simply display a 2D picture of the robotic head.

Build a real-time 3D particle model using Three.js and custom GLSL shaders.

### Robotic head structure

Create a symmetrical, front-facing robotic helmet inspired by futuristic mechanical intelligence.

Its recognizable features should include:

- Angular mechanical forehead.
- Central illuminated forehead energy core.
- Symmetrical eye sockets.
- Narrow, aggressive glowing red eyes.
- Metallic facial contours.
- Angular cheek structures.
- Mechanical jaw.
- Defined chin.
- Curved side armor structures.
- Layered robotic plating.

The head should look like a complex mechanical structure, not a human face.

### Particle construction

Build the head using a large number of particles.

Use a combination of:

1. Dense particles forming the main helmet surface.
2. Fine particles defining mechanical edges.
3. Bright white particles defining important contours.
4. Red particles defining armor sections.
5. Bright red particle clusters forming the eyes.
6. A concentrated red-white energy core on the forehead.
7. Sparse particles escaping from the helmet surface.

Use a combination of parametric geometry, mesh sampling, custom procedural surfaces and shader-based particle rendering.

A procedural mesh can be used as the source geometry, but the visible final representation must be particle-based.

### Particle appearance

Particles should vary in:

- Size.
- Brightness.
- Opacity.
- Color.
- Density.
- Motion.

Use additive blending for luminous particles.

Use a combination of red and white points.

White particles should define the structural details, while red particles should emphasize the mechanical architecture.

### Surrounding particle field

The particle system must extend beyond the head.

Create large flowing particle streams across the background.

The streams should resemble the flowing red-and-white particle waves in the finalized reference image.

Include:

- Sweeping particle ribbons.
- Curved flowing particle streams.
- Fine drifting particles.
- Randomly dispersed particles.
- Subtle particle trails.
- Dense and sparse particle regions.
- Organic flowing structures.

The particle streams should extend from the central head toward both sides of the screen.

Do not create excessive circular orbital rings. The preferred visual is a combination of a detailed robotic head and flowing particle waves.

### Particle animation

The central particle head should:

- Slowly rotate or subtly shift.
- Have continuously moving particles.
- Maintain its recognizable robotic shape.
- Display subtle energy fluctuations.
- Produce occasional particle bursts.
- Have animated red eye illumination.
- Have a pulsing forehead energy core.

The surrounding particle field should flow continuously.

### Cursor interaction

Implement GPU-accelerated particle interaction.

When the user moves the mouse:

- Nearby particles should move away or swirl.
- The particle field should react to cursor movement.
- The particles should gradually return to their original positions.
- The head should respond with subtle camera parallax.

Use GPU shaders and a suitable particle simulation approach.

Do not make the entire particle head disappear when the mouse moves.

### Performance

Target a smooth 60 FPS where hardware permits.

Use:

- BufferGeometry.
- Custom vertex shaders.
- Custom fragment shaders.
- Instancing or efficient point rendering.
- GPU-side animation.
- Adaptive particle density.

Provide lower particle counts on weaker systems.

Use `requestAnimationFrame()` efficiently.

The visual must remain responsive while Gemini generates responses and while audio is playing.

---

## C. RIGHT SECTION — CONVERSATION

The right side should display the actual conversation between the user and ULTRON.

Use the following visual structure:

```text
[ CONVERSATION ]

> YOU                                  TIME

Hey Ultron, what's my current
system status?


> ULTRON                               TIME

Your system is online.

CPU usage is XX%, GPU XX%,
and RAM at XX GB of XX GB.

Everything is running normally.
_
```

### Conversation functionality

Display real conversation messages.

User messages should use:

- Red `> YOU` heading.
- White message text.
- Muted timestamp.

ULTRON messages should use:

- Red `> ULTRON` heading.
- White message text.
- Muted timestamp.

### Chat behavior

- Automatically append user messages.
- Automatically append Gemini responses.
- Maintain conversation history.
- Preserve message order.
- Scroll the conversation area to the latest message when necessary.
- Display timestamps.
- Support multiline messages.
- Handle long responses without breaking the layout.

Do not use decorative placeholder messages once the application is running.

The initial interface may show a subtle welcome message, but actual conversation content must come from the backend.

### Text input

Provide a minimal message input at the bottom of the conversation section or an unobtrusive floating input area.

It should support:

- Typing messages.
- Enter to send.
- Shift + Enter for a new line.
- Sending messages to Gemini.
- Displaying the generated response.
- Playing the generated response through ULTRON's voice engine.

The text input must visually integrate into the borderless interface.

---

# 5. BOTTOM VOICE CONTROL DOCK

Recreate the microphone and waveform area from the final reference image, but make it functional.

The dock should be positioned near the bottom centre of the screen.

It must not look like a conventional macOS dock or a large rectangular panel.

Use a minimal floating control arrangement:

```text
       [ MIC ]      · · · | WAVEFORM | · · ·      [ LISTENING... ]
```

### Microphone control

Create a circular microphone indicator with a red outline and white microphone icon.

Clicking it should start or stop voice interaction.

### Voice states

Implement the following application states:

| State | Display |
|---|---|
| Idle | STANDBY |
| Listening | LISTENING... |
| Speech detected | SPEECH DETECTED |
| Processing | THINKING... |
| Speaking | ULTRON SPEAKING... |
| Error | MICROPHONE ERROR |

The microphone icon and status should update according to the actual backend state.

### Waveform

Create an animated red-and-white waveform.

The waveform must respond to actual audio amplitude.

When the microphone is active, visualize microphone input.

When ULTRON is speaking, visualize generated or playing audio.

When idle, show a subtle standby animation.

Do not use a permanently looping decorative waveform as a substitute for real audio visualization.

### Voice interaction

The microphone control should trigger the existing Python recording and speech recognition pipeline.

The recognized text should be sent to Gemini.

Gemini's response should be converted to speech using the existing Kokoro and ULTRON voice effects.

The audio must play directly through the system speakers without creating intermediate WAV files.

---

# 6. PYTHON VOICE ENGINE INTEGRATION

This section is extremely important.

The supplied Python code already contains a working Gemini voice chatbot.

Preserve its implementation and behavior.

Do not rewrite the entire voice engine from scratch.

Refactor the existing code into reusable backend functions and asynchronous/thread-safe operations.

### Preserve the existing configuration

Gemini:

```python
MODEL = "gemini-3.5-flash-lite"
```

Preserve the supplied Gemini system instruction and conversation history behavior.

Read the API key from:

```python
GEMINI_API_KEY
```

Use `.env` and never expose the key to frontend JavaScript.

Kokoro:

```python
TTS_SAMPLE_RATE = 24000
VOICE = "am_onyx"
DEFAULT_SPEED = 1.20
```

Preserve the existing voice effects:

```python
pitch_steps = -2.0
metallic_mix = 1.0
modulation_mix = 0.125
distortion = 2.15
```

Preserve:

- Kokoro speech generation.
- Pitch shifting.
- Metallic resonance.
- Mechanical modulation.
- Electronic distortion.
- High-frequency filtering.
- Audio normalization.
- Direct SoundDevice playback.

### Microphone configuration

Preserve the existing microphone settings:

```python
SILENCE_DURATION = 1.5
MAX_RECORD_DURATION = 60
START_TIMEOUT = 10
CHUNK_DURATION = 0.1
PRE_ROLL_DURATION = 0.4

MIN_SPEECH_THRESHOLD = 0.006
NOISE_MULTIPLIER = 2.0
```

Preserve:

- Background noise calibration.
- Voice activity detection.
- Pre-roll recording.
- Silence detection.
- Audio filtering.
- Audio amplification.
- Resampling to 16 kHz.
- Google Speech Recognition.
- English India recognition (`en-IN`).

### Backend refactoring

The original chatbot runs in a blocking `while True` loop.

Do not run this loop directly inside FastAPI.

Refactor it into independently callable operations:

```python
initialize_voice_engine()
start_listening()
stop_listening()
process_user_audio()
recognize_speech()
generate_gemini_response()
generate_kokoro_speech()
apply_ultron_effects()
play_audio()
```

These are suggested interfaces; retain and reuse the existing implementations wherever possible.

Use background threads for microphone recording, TTS generation and blocking audio operations.

Ensure that the FastAPI event loop remains responsive.

### Critical audio requirements

1. Do not block the UI while recording.
2. Do not block the UI while Gemini is processing.
3. Do not block the UI while Kokoro generates speech.
4. Prevent simultaneous microphone sessions.
5. Handle microphone device errors.
6. Allow the user to stop an active recording.
7. Prevent audio playback from freezing the dashboard.
8. Cleanly stop audio streams when the application shuts down.

If the existing speech playback uses blocking SoundDevice operations, move that operation into a worker thread.

Do not save generated speech to disk.

---

# 7. GEMINI INTEGRATION

Use the existing Google GenAI SDK.

Gemini should remain the intelligence layer.

### Requirements

- Maintain conversation history throughout the application session.
- Send user messages to Gemini.
- Receive actual Gemini responses.
- Display the responses in the conversation section.
- Send the response to Kokoro TTS.
- Play the processed voice response.
- Support both text and voice input.
- Handle API errors gracefully.
- Handle empty responses.
- Display THINKING status while Gemini is processing.

Ensure that text input and voice input use the same conversation history.

Avoid duplicate messages when switching between text and voice interactions.

---

# 8. REAL-TIME COMMUNICATION

Use WebSockets between FastAPI and the frontend.

Suggested endpoint:

```text
/ws
```

The frontend must receive structured events from the backend.

Suggested event types:

```json
{
  "type": "system_stats",
  "data": {
    "cpu": 28,
    "gpu": 42,
    "ram": 54,
    "ram_used": 8.6,
    "ram_total": 16.0
  }
}
```

```json
{
  "type": "conversation",
  "role": "user",
  "text": "Hello Ultron",
  "timestamp": "17:05:22"
}
```

```json
{
  "type": "conversation",
  "role": "ultron",
  "text": "Hello. How may I assist you?",
  "timestamp": "17:05:24"
}
```

```json
{
  "type": "voice_state",
  "state": "listening"
}
```

```json
{
  "type": "audio_level",
  "level": 0.45
}
```

```json
{
  "type": "system_status",
  "status": "online"
}
```

Use a clean, documented event protocol.

Implement reconnection handling so that a temporary WebSocket disconnection does not crash the application.

---

# 9. APPLICATION STATES

Create a centralized application state manager.

Possible states:

```text
INITIALIZING
IDLE
LISTENING
RECORDING
PROCESSING
THINKING
GENERATING_VOICE
SPEAKING
ERROR
SHUTTING_DOWN
```

Synchronize the following elements:

- Microphone indicator.
- Voice status text.
- Waveform animation.
- Conversation messages.
- Central particle head.

### State-based particle effects

Idle:
- Slow particle movement.
- Dim red eye illumination.
- Subtle energy core.

Listening:
- Slightly increased particle activity.
- Eye illumination becomes brighter.
- Waveform responds to microphone input.

Thinking:
- Forehead core pulses.
- Small particles circulate around the head.
- Subtle increase in particle movement.

Speaking:
- Head glows more intensely.
- Red and white particles pulse with audio amplitude.
- Waveform responds to generated speech.

Error:
- Display a clear error state.
- Do not crash the particle renderer.

These effects must be driven by actual application state, not random unrelated animations.

---

# 10. PROJECT STRUCTURE

Create a clean, modular project.

Use this suggested structure:

```text
PROTOTYPE_2/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── gemini_engine.py
│   ├── voice_engine.py
│   ├── microphone.py
│   ├── tts_engine.py
│   ├── audio_effects.py
│   ├── system_monitor.py
│   ├── websocket_manager.py
│   └── state_manager.py
│
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   │
│   ├── src/
│   │   ├── main.js
│   │   ├── style.css
│   │   ├── websocket.js
│   │   ├── dashboard.js
│   │   ├── conversation.js
│   │   ├── system-monitor.js
│   │   ├── voice-controls.js
│   │   ├── audio-visualizer.js
│   │   │
│   │   └── particles/
│   │       ├── scene.js
│   │       ├── particle-head.js
│   │       ├── particle-field.js
│   │       ├── shaders.js
│   │       └── interaction.js
│   │
│   └── public/
│
├── assets/
│   ├── icons/
│   └── textures/
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── setup.bat
├── run.bat
└── stop.bat
```

You may modify this structure if a better architecture is necessary, but keep the code modular and understandable.

---

# 11. LOCAL HOSTING AND EXECUTION

The application must run locally on Windows.

Use:

```text
http://127.0.0.1:8000
```

FastAPI should serve the production frontend build.

Use Vite for development.

Provide:

- Backend setup.
- Frontend dependency installation.
- Production frontend build.
- Local server startup.
- Shutdown script.

### Setup script

Create `setup.bat` to:

1. Check Python availability.
2. Check Node.js and npm availability.
3. Create a Python virtual environment.
4. Install Python dependencies.
5. Install frontend dependencies.
6. Create `.env` from `.env.example` if it does not exist.
7. Build the frontend.
8. Display the next steps.

Do not overwrite an existing `.env` file.

### Run script

Create `run.bat` to:

1. Activate the virtual environment.
2. Verify that the frontend build exists.
3. Start FastAPI.
4. Open the browser at `http://127.0.0.1:8000`.
5. Keep the terminal open to display logs.

The browser should open automatically only after the server has started successfully.

### Stop script

Create `stop.bat` or document a reliable way to stop the server and its child processes.

Avoid killing unrelated Python processes.

---

# 12. SECURITY AND CONFIGURATION

Use:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

Keep `.env` out of Git.

Never send the API key to the browser.

Add `.env` to `.gitignore`.

Validate required configuration on startup.

If the API key is missing, show a useful backend error rather than silently failing.

Do not expose arbitrary Python execution through the frontend.

Restrict local API operations to the application functionality.

---

# 13. RESPONSIVE DESIGN

The primary target is a desktop monitor.

Optimize for:

- 1920 × 1080.
- 1600 × 900.
- 1366 × 768.
- 2560 × 1440.

The central particle head should remain the main visual focus.

On smaller screens:

- Reduce particle density.
- Reduce the size of the central head.
- Keep system information readable.
- Keep the conversation section usable.
- Avoid overlapping UI components.
- Keep the voice controls accessible.

Do not introduce ordinary mobile navigation.

---

# 14. PERFORMANCE OPTIMIZATION

The particle engine must not interfere with voice interaction.

Implement:

- Adaptive rendering resolution.
- Adaptive particle count.
- GPU-based particle movement where possible.
- Efficient WebSocket event handling.
- Limited DOM updates.
- Throttled system-stat updates.
- Proper resource disposal.
- Efficient audio processing.
- Background workers for expensive Python operations.

The interface must not freeze when:

- Gemini takes several seconds to respond.
- Kokoro generates a long response.
- The microphone is recording.
- Audio is playing.
- System monitoring is active.

Provide a fallback visual mode if WebGL 2.0 is unavailable.

---

# 15. ERROR HANDLING

Handle at least the following:

- Gemini API authentication errors.
- Gemini rate limits.
- Network failures.
- Empty Gemini responses.
- Missing microphone.
- Microphone permission or device errors.
- Audio device unavailable.
- Kokoro initialization failure.
- TTS generation errors.
- NVIDIA monitoring unavailable.
- WebSocket disconnection.
- WebGL initialization failure.
- Frontend asset loading failure.

Errors should be logged in the backend terminal and displayed appropriately in the UI.

Do not allow one failed subsystem to terminate the entire application unnecessarily.

For example, failure of GPU monitoring should not stop voice interaction.

---

# 16. TESTING AND ACCEPTANCE CHECKLIST

Do not consider the project complete until the following are tested.

### Visual testing

- [ ] Full-screen black interface.
- [ ] Red and white visual theme.
- [ ] Central particle-based robotic head.
- [ ] Head has recognizable mechanical structure.
- [ ] Flowing particle streams across the background.
- [ ] Particle interaction with mouse movement.
- [ ] Left-side system monitor.
- [ ] Right-side conversation.
- [ ] Bottom microphone and waveform dock.
- [ ] No unwanted borders or boxed dashboard cards.
- [ ] No ULTRON title at the top.
- [ ] No CORE ONLINE indicator.
- [ ] No unwanted page scrolling.
- [ ] Layout closely matches the supplied final reference image.

### System monitoring

- [ ] CPU information updates.
- [ ] GPU information updates when supported.
- [ ] RAM information updates.
- [ ] CPU and GPU graphs animate using real values.
- [ ] No hardcoded hardware statistics.

### Voice testing

- [ ] Microphone starts from the UI.
- [ ] Microphone detects speech.
- [ ] Voice activity detection works.
- [ ] Speech recognition works in en-IN.
- [ ] Recognized text appears in the conversation.
- [ ] Gemini generates a response.
- [ ] Response appears in the conversation.
- [ ] Kokoro generates speech.
- [ ] ULTRON metallic effects are applied.
- [ ] Audio plays directly through speakers.
- [ ] No intermediate WAV files are saved.
- [ ] UI remains responsive during audio processing.
- [ ] Voice can be stopped safely.

### Chat testing

- [ ] Text input works.
- [ ] Enter sends a message.
- [ ] Shift + Enter creates a new line.
- [ ] Gemini receives text input.
- [ ] Gemini response appears.
- [ ] Text response is spoken by ULTRON.
- [ ] Conversation history is maintained.
- [ ] No duplicated messages.

### Application testing

- [ ] Setup script works.
- [ ] Run script works.
- [ ] Application loads at `127.0.0.1:8000`.
- [ ] WebSocket connects.
- [ ] WebSocket reconnects after temporary disconnection.
- [ ] Backend logs are readable.
- [ ] No fatal JavaScript errors.
- [ ] No fatal Python errors.
- [ ] Application shuts down cleanly.

---

# 17. DEVELOPMENT EXECUTION INSTRUCTIONS

Work directly inside:

`B:\MTech\Codes\ULTRON\PROTOTYPE_2`

Follow these steps in order.

**Phase 1 — Inspect**

- Inspect the working directory.
- Inspect the supplied Python chatbot code.
- Identify existing dependencies.
- Understand the Gemini, Kokoro, microphone and audio-processing pipeline.
- Do not overwrite useful existing files without inspection.

**Phase 2 — Backend**

- Refactor the supplied chatbot into modular backend components.
- Preserve the existing voice-processing parameters.
- Integrate Gemini.
- Implement microphone control.
- Implement direct audio playback.
- Implement system monitoring.
- Implement WebSocket communication.

**Phase 3 — Frontend**

- Build the complete dashboard.
- Match the supplied image closely.
- Implement the Three.js particle robotic head.
- Implement the surrounding particle streams.
- Implement cursor interaction.
- Implement live system statistics.
- Implement the conversation interface.
- Implement the microphone dock and waveform.

**Phase 4 — Integration**

- Connect all frontend controls to the Python backend.
- Synchronize voice states.
- Synchronize Gemini responses.
- Synchronize audio visualization.
- Synchronize system monitoring.

**Phase 5 — Testing**

- Install dependencies.
- Run the application.
- Test all major features.
- Fix errors.
- Verify the UI at desktop resolutions.
- Verify that voice processing does not freeze the frontend.

**Phase 6 — Final delivery**

Provide:

1. Complete project directory.
2. All Python source files.
3. All frontend source files.
4. Shader files.
5. Requirements file.
6. Environment template.
7. Setup script.
8. Run script.
9. Stop script.
10. README with installation and usage instructions.

Finally, launch the completed application and confirm the local URL.

---

# 18. IMPORTANT DEVELOPMENT RULES

1. Do not produce a static HTML mockup and call it complete.
2. Do not use the reference screenshot as the actual application background.
3. Do not substitute a static robotic head image for the particle-based 3D head.
4. Do not replace Gemini with another AI provider.
5. Do not replace Kokoro with another TTS engine.
6. Do not remove the existing metallic voice effects.
7. Do not save generated audio to intermediate files.
8. Do not hardcode CPU, GPU or RAM usage.
9. Do not create decorative buttons that do nothing.
10. Do not use fake chat messages after initialization.
11. Do not use placeholder waveforms as actual audio visualization.
12. Do not freeze the frontend during Python operations.
13. Do not expose the Gemini API key.
14. Do not leave incomplete TODO sections for core functionality.
15. Do not stop at implementation; actually run and test the application.

If a technical limitation prevents an exact implementation, choose the closest functional alternative and document the limitation.

**Prioritize visual fidelity, actual functionality, modular architecture and performance.**

# FINAL OBJECTIVE

Build a fully functional personal AI assistant that looks and behaves like the supplied ULTRON dashboard reference.

The final application should combine:

- A cinematic, particle-based robotic intelligence at the centre.
- A continuously flowing red-and-white particle environment.
- Real-time CPU, GPU and RAM monitoring.
- A live Gemini conversation interface.
- Natural microphone-based voice interaction.
- Kokoro TTS with the existing ULTRON metallic voice effects.
- A responsive audio waveform and microphone interface.
- A reliable Python backend and real-time WebSocket connection.

The result should feel like operating an advanced futuristic AI computer system, not using a conventional chatbot website.

**Build the complete application, run it locally, test it, fix all major errors and leave ULTRON ready to use at `http://127.0.0.1:8000`.**
