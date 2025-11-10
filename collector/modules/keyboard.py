"""
Keyboard input logger module.
Logs key events and saves output as jsonl.
"""

import json
import threading
from pynput import keyboard
import datetime

class KeyboardLogger:
    def __init__(self, config, labeler, storage):
        self.config = config
        self.labeler = labeler
        self.storage = storage
        self.listener = None
        self.running = False
        self.file = None

    def _on_press(self, key):
        try:
            key_str = key.char
        except AttributeError:
            key_str = str(key)
        event = {
            "event": "press",
            "key": key_str,
            "timestamp": datetime.datetime.now().isoformat(),
            "os": self.labeler["os"],
            "desktop_env": self.labeler["desktop_env"],
            "metadata": self.config.get("metadata", {})
        }
        self.file.write(json.dumps(event) + "\n")
        self.file.flush()

    def _on_release(self, key):
        try:
            key_str = key.char
        except AttributeError:
            key_str = str(key)
        event = {
            "event": "release",
            "key": key_str,
            "timestamp": datetime.datetime.now().isoformat(),
            "os": self.labeler["os"],
            "desktop_env": self.labeler["desktop_env"],
            "metadata": self.config.get("metadata", {})
        }
        self.file.write(json.dumps(event) + "\n")
        self.file.flush()

    def start(self):
        self.running = True
        filename = f"keyboard_{datetime.datetime.now().strftime('%H-%M-%S')}.jsonl"
        self.file = open(self.storage.save_file(filename, b"", mode="wb"), "a", encoding="utf-8")
        self.listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        )
        self.listener.start()
        print("KeyboardLogger started.")

    def stop(self):
        self.running = False
        if self.listener:
            self.listener.stop()
        if self.file:
            self.file.close()
        print("KeyboardLogger stopped.")
