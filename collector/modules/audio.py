"""
Audio capture module.
Handles system audio output recording and saves output as mp3.
"""

import threading
import datetime
import numpy as np
import sounddevice as sd
import tempfile
import subprocess
import os

class AudioCapture:
    def __init__(self, config, labeler, storage, duration=60):
        self.config = config
        self.labeler = labeler
        self.storage = storage
        self.duration = duration  # seconds per chunk
        self.running = False
        self.thread = None

    def _record_chunk(self):
        # Platform-specific: select correct input device for system audio
        # For prototype, use default input (may be microphone)
        samplerate = 44100
        channels = 2
        print("Recording audio chunk...")
        audio = sd.rec(int(self.duration * samplerate), samplerate=samplerate, channels=channels, dtype='int16')
        sd.wait()
        return audio

    def _encode_mp3(self, wav_path, mp3_path):
        # Use ffmpeg to convert wav to mp3
        subprocess.run([
            "ffmpeg", "-y", "-i", wav_path, "-codec:a", "libmp3lame", "-qscale:a", "2", mp3_path
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def _capture_loop(self):
        while self.running:
            audio = self._record_chunk()
            # Save to temp wav file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as wav_file:
                wav_path = wav_file.name
                # Write WAV header and data
                import soundfile as sf
                sf.write(wav_path, audio, 44100)
            # Prepare mp3 filename
            timestamp = datetime.datetime.now().strftime('%H-%M-%S')
            filename = f"audio_{timestamp}.mp3"
            mp3_path = self.storage.save_file(filename, b"", mode="wb")
            # Encode to mp3
            self._encode_mp3(wav_path, mp3_path)
            # Optionally, save metadata as sidecar JSON
            meta = {
                "os": self.labeler["os"],
                "desktop_env": self.labeler["desktop_env"],
                "timestamp": timestamp,
                "metadata": self.config.get("metadata", {})
            }
            with open(mp3_path + ".json", "w", encoding="utf-8") as meta_file:
                import json
                json.dump(meta, meta_file)
            os.remove(wav_path)

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()
        print("AudioCapture started.")

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
        print("AudioCapture stopped.")
