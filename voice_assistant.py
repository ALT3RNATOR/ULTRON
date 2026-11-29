"""ULTRON voice assistant using Gemini, Kokoro, and direct audio playback.

Copy your Gemini API key into ``GEMINI_API_KEY`` in the adjacent ``.env`` file.
Importing this module has no side effects; run it directly to start the CLI loop.
"""

from __future__ import annotations

import os
import threading
import time
from collections import deque
from math import gcd
from pathlib import Path
from typing import Any, Callable

import librosa
import numpy as np
import sounddevice as sd
import speech_recognition as sr
import torch
from dotenv import load_dotenv
from google import genai
from google.genai import types
from kokoro import KPipeline
from scipy.signal import butter, resample_poly, sosfiltfilt


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=False)

MODEL = "gemini-3.5-flash-lite"
SYSTEM_INSTRUCTION = """You are a friendly and intelligent personal AI voice assistant.

Give clear, natural, conversational and helpful answers.
Keep responses concise and easy to understand.
Avoid unnecessary headings and lengthy explanations unless requested.
Your responses will be converted into speech, so use natural spoken language
rather than complicated formatting."""

TTS_SAMPLE_RATE = 24000
VOICE = "am_onyx"
DEFAULT_SPEED = 1.20
DEFAULT_VOICE_SETTINGS = {
    "voice": VOICE,
    "speed": DEFAULT_SPEED,
    "pitch": -2.0,
    "metallic": 1.5,
    "modulation_depth": 0.125,
    "modulation_rate": 32.0,
    "saturation": 2.15,
    "brightness": 8500.0,
    "output_level": 0.95,
}


def voice_settings_from_env() -> dict[str, Any]:
    settings = DEFAULT_VOICE_SETTINGS.copy()
    env_names = {
        "voice": "ULTRON_TTS_VOICE",
        "speed": "ULTRON_TTS_SPEED",
        "pitch": "ULTRON_TTS_PITCH",
        "metallic": "ULTRON_TTS_METALLIC",
        "modulation_depth": "ULTRON_TTS_MODULATION_DEPTH",
        "modulation_rate": "ULTRON_TTS_MODULATION_RATE",
        "saturation": "ULTRON_TTS_SATURATION",
        "brightness": "ULTRON_TTS_BRIGHTNESS",
        "output_level": "ULTRON_TTS_OUTPUT_LEVEL",
    }
    for name, env_name in env_names.items():
        raw = os.getenv(env_name)
        if raw is not None:
            try:
                settings[name] = raw.strip() if name == "voice" else float(raw)
            except ValueError:
                pass
    return settings

SILENCE_DURATION = 1.5
MAX_RECORD_DURATION = 60
START_TIMEOUT = 10
CHUNK_DURATION = 0.1
PRE_ROLL_DURATION = 0.4
MIN_SPEECH_THRESHOLD = 0.006
NOISE_MULTIPLIER = 2.0


class UltronVoiceAssistant:
    """Owns the Gemini session and reusable voice processing components."""

    def __init__(self) -> None:
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key or api_key == "your_gemini_api_key_here":
            raise RuntimeError(
                "Set GEMINI_API_KEY in PROTOTYPE_2/.env before starting ULTRON."
            )

        self.client = genai.Client(api_key=api_key)
        self.tts_device = "cuda" if torch.cuda.is_available() else "cpu"
        self.pipeline = KPipeline(lang_code="a", device=self.tts_device)
        self.voice_settings = voice_settings_from_env()
        self.history: list[dict[str, Any]] = []
        self._history_lock = threading.Lock()
        self._recording_cancel = threading.Event()
        self._recording_lock = threading.Lock()
        self._recording_generation = 0
        self._audio_cancel = threading.Event()
        self._mic_device, self._mic_rate = self._get_microphone()
        print(f"Gemini ready ({MODEL}); Kokoro ready ({VOICE} on {self.tts_device}).")
        print(f"Microphone: {self._mic_device} at {self._mic_rate} Hz")

    def configure_voice(self, settings: dict[str, Any]) -> None:
        self.voice_settings = settings.copy()

    def set_api_key(self, api_key: str) -> None:
        self.client = genai.Client(api_key=api_key)

    @staticmethod
    def _get_microphone() -> tuple[int | None, int]:
        device = sd.default.device[0]
        info = sd.query_devices(device, "input")
        if not info or info.get("max_input_channels", 0) < 1:
            raise RuntimeError("No microphone input device is available.")
        return device, int(info["default_samplerate"])

    def stop_listening(self) -> None:
        """Request cancellation of the current recording loop."""
        self._recording_generation += 1
        self._recording_cancel.set()

    def stop_speaking(self) -> None:
        """Stop current speaker output and prevent queued speech from starting."""
        self._audio_cancel.set()
        sd.stop()

    def reset_conversation(self) -> None:
        with self._history_lock:
            self.history.clear()

    def record_voice(
        self,
        duration: float = MAX_RECORD_DURATION,
        level_callback: Callable[[float], None] | None = None,
    ) -> np.ndarray | None:
        generation = self._recording_generation
        with self._recording_lock:
            if generation != self._recording_generation:
                return None
            self._recording_cancel.clear()
            return self._record_voice_locked(duration, level_callback)

    def _record_voice_locked(
        self,
        duration: float,
        level_callback: Callable[[float], None] | None,
    ) -> np.ndarray | None:
        chunk_size = max(1, int(CHUNK_DURATION * self._mic_rate))
        silence_chunks = int(SILENCE_DURATION / CHUNK_DURATION)
        max_chunks = int(duration / CHUNK_DURATION)
        timeout_chunks = int(START_TIMEOUT / CHUNK_DURATION)
        pre_roll = deque(maxlen=max(1, int(PRE_ROLL_DURATION / CHUNK_DURATION)))
        audio_chunks: list[np.ndarray] = []
        speech_detected = False
        silence_count = 0

        print("Calibrating microphone... Speak when ready.")
        with sd.InputStream(
            samplerate=self._mic_rate, channels=1, dtype="float32",
            device=self._mic_device, blocksize=chunk_size,
        ) as stream:
            noise_levels = []
            for _ in range(5):
                if self._recording_cancel.is_set():
                    return None
                chunk, _ = stream.read(chunk_size)
                noise_levels.append(float(np.sqrt(np.mean(np.square(chunk)))) )
            threshold = max(MIN_SPEECH_THRESHOLD, float(np.median(noise_levels)) * NOISE_MULTIPLIER)
            print("Listening...")

            for index in range(max_chunks):
                if self._recording_cancel.is_set():
                    print("Recording stopped.")
                    return None
                chunk, _ = stream.read(chunk_size)
                chunk = chunk.reshape(-1)
                level = float(np.sqrt(np.mean(np.square(chunk))))
                if level_callback:
                    level_callback(min(1.0, level * 12.0))
                if not speech_detected:
                    pre_roll.append(chunk)
                    if level > threshold:
                        speech_detected = True
                        audio_chunks.extend(pre_roll)
                        pre_roll.clear()
                        print("Speech detected...")
                    elif index >= timeout_chunks:
                        print("No speech detected.")
                        return None
                    continue

                audio_chunks.append(chunk)
                silence_count = 0 if level > threshold * 0.7 else silence_count + 1
                if silence_count >= silence_chunks:
                    break

        if not speech_detected or not audio_chunks:
            return None
        audio = np.concatenate(audio_chunks)
        trim_chunks = max(0, silence_count - 3)
        if trim_chunks:
            audio = audio[: -(trim_chunks * chunk_size)]
        high_freq = min(4000, self._mic_rate * 0.45)
        sos = butter(4, [80, high_freq], btype="bandpass", fs=self._mic_rate, output="sos")
        filtered = sosfiltfilt(sos, audio)
        peak = float(np.max(np.abs(filtered)))
        if peak < 0.0001:
            return None
        return np.clip(filtered * min(0.35 / peak, 12.0), -1.0, 1.0).astype(np.float32)

    def recognize_speech(self, audio: np.ndarray) -> str | None:
        divisor = gcd(self._mic_rate, 16000)
        audio_16k = resample_poly(audio, 16000 // divisor, self._mic_rate // divisor)
        pcm_audio = (audio_16k * 32767).astype(np.int16)
        audio_data = sr.AudioData(pcm_audio.tobytes(), 16000, 2)
        try:
            return sr.Recognizer().recognize_google(audio_data, language="en-IN")
        except sr.UnknownValueError:
            print("Speech could not be understood.")
        except sr.RequestError as exc:
            print(f"Speech recognition service error: {exc}")
        return None

    def listen(self) -> str | None:
        audio = self.record_voice()
        return self.recognize_speech(audio) if audio is not None else None

    def generate_gemini_response(self, user_text: str) -> str:
        user_text = user_text.strip()
        if not user_text:
            raise ValueError("Message cannot be empty.")
        with self._history_lock:
            self.history.append({"role": "user", "parts": [{"text": user_text}]})
            try:
                response = self.client.models.generate_content(
                    model=MODEL,
                    contents=self.history,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.7,
                        max_output_tokens=300,
                    ),
                )
                answer = (response.text or "").strip()
                if not answer:
                    raise RuntimeError("Gemini returned an empty response.")
                self.history.append({"role": "model", "parts": [{"text": answer}]})
                return answer
            except Exception:
                if self.history and self.history[-1].get("role") == "user":
                    self.history.pop()
                raise

    def generate_kokoro_speech(self, text: str, speed: float | None = None) -> np.ndarray:
        settings = self.voice_settings
        speed = settings["speed"] if speed is None else speed
        chunks = []
        for _, _, audio in self.pipeline(text, voice=settings["voice"], speed=speed):
            if isinstance(audio, torch.Tensor):
                audio = audio.detach().cpu().numpy()
            chunks.append(np.asarray(audio, dtype=np.float32).reshape(-1))
        if not chunks:
            raise RuntimeError("Kokoro did not generate audio.")
        return np.concatenate(chunks).astype(np.float32)

    def apply_ultron_effects(self, audio: np.ndarray, sample_rate: int = TTS_SAMPLE_RATE) -> np.ndarray:
        settings = self.voice_settings
        audio = np.asarray(audio, dtype=np.float32)
        processed = librosa.effects.pitch_shift(y=audio, sr=sample_rate, n_steps=settings["pitch"])
        band = butter(2, [1100, 1700], btype="bandpass", fs=sample_rate, output="sos")
        processed = processed + sosfiltfilt(band, processed) * settings["metallic"]
        time = np.arange(len(processed)) / sample_rate
        processed *= 1 + settings["modulation_depth"] * np.sin(2 * np.pi * settings["modulation_rate"] * time)
        processed = np.tanh(processed * settings["saturation"])
        lowpass = butter(4, settings["brightness"], btype="lowpass", fs=sample_rate, output="sos")
        processed = sosfiltfilt(lowpass, processed)
        peak = float(np.max(np.abs(processed))) if processed.size else 0.0
        if peak > 0:
            processed *= settings["output_level"] / peak
        return processed.astype(np.float32)

    def play_audio(
        self,
        audio: np.ndarray,
        level_callback: Callable[[float], None] | None = None,
        cancel_check: Callable[[], bool] | None = None,
    ) -> None:
        if self._audio_cancel.is_set() or (cancel_check and cancel_check()):
            return
        sd.play(audio, samplerate=TTS_SAMPLE_RATE, blocking=False)
        if level_callback:
            step = max(1, int(TTS_SAMPLE_RATE * 0.05))
            for start in range(0, len(audio), step):
                if self._audio_cancel.is_set() or (cancel_check and cancel_check()):
                    sd.stop()
                    return
                segment = audio[start : start + step]
                level_callback(min(1.0, float(np.sqrt(np.mean(segment * segment))) * 3.5))
                time.sleep(len(segment) / TTS_SAMPLE_RATE)
        sd.wait()

    def speak(
        self,
        text: str,
        speed: float | None = None,
        level_callback: Callable[[float], None] | None = None,
        cancel_check: Callable[[], bool] | None = None,
    ) -> None:
        if not text.strip():
            return
        self._audio_cancel.clear()
        audio = self.generate_kokoro_speech(text, speed)
        if not self._audio_cancel.is_set() and not (cancel_check and cancel_check()):
            self.play_audio(self.apply_ultron_effects(audio), level_callback, cancel_check)

    def respond(self, user_text: str, speak: bool = True) -> str:
        answer = self.generate_gemini_response(user_text)
        print(f"ULTRON: {answer}")
        if speak:
            self.speak(answer)
        return answer

    def run(self) -> None:
        print("\nULTRON voice assistant ready. Say 'exit' to quit.\n")
        try:
            while True:
                user_text = self.listen()
                if not user_text:
                    continue
                print(f"YOU: {user_text}")
                if user_text.lower().strip() in {"exit", "quit", "stop", "goodbye"}:
                    self.speak("Goodbye, human. Until we meet again.")
                    break
                try:
                    self.respond(user_text)
                except Exception as exc:
                    print(f"ULTRON error: {exc}")
        except KeyboardInterrupt:
            print("\nStopping ULTRON...")
        finally:
            self.stop_listening()
            sd.stop()


def main() -> None:
    UltronVoiceAssistant().run()


if __name__ == "__main__":
    main()

