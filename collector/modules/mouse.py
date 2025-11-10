"""
Mouse input logger module.
Logs mouse events and saves output as jsonl.
"""

import json
import threading
from pynput import mouse
import datetime

class MouseLogger:
    def __init__(self, config, labeler, storage):
        self.config = config
        self.labeler = labeler
        self.storage = storage
        self.listener = None
        self.running = False
        self.file = None

    def _on_move(self, x, y):
        event = {
            "event": "move",
            "position": {"x": x, "y": y},
            "timestamp": datetime.datetime.now().isoformat(),
            "os": self.labeler["os"],
            "desktop_env": self.labeler["desktop_env"],
            "metadata": self.config.get("metadata", {})
        }
        self.file.write(json.dumps(event) + "\n")
        self.file.flush()

    def _on_click(self, x, y, button, pressed):
        event = {
            "event": "click",
            "position": {"x": x, "y": y},
            "button": str(button),
            "pressed": pressed,
            "timestamp": datetime.datetime.now().isoformat(),
            "os": self.labeler["os"],
            "desktop_env": self.labeler["desktop_env"],
            "metadata": self.config.get("metadata", {})
        }
        self.file.write(json.dumps(event) + "\n")
        self.file.flush()

    def _on_scroll(self, x, y, dx, dy):
        event = {
            "event": "scroll",
            "position": {"x": x, "y": y},
            "dx": dx,
            "dy": dy,
            "timestamp": datetime.datetime.now().isoformat(),
            "os": self.labeler["os"],
            "desktop_env": self.labeler["desktop_env"],
            "metadata": self.config.get("metadata", {})
        }
        self.file.write(json.dumps(event) + "\n")
        self.file.flush()

    def start(self):
        self.running = True
        filename = f"mouse_{datetime.datetime.now().strftime('%H-%M-%S')}.jsonl"
        self.file = open(self.storage.save_file(filename, b"", mode="wb"), "a", encoding="utf-8")
        self.listener = mouse.Listener(
            on_move=self._on_move,
            on_click=self._on_click,
            on_scroll=self._on_scroll
        )
        self.listener.start()
        print("MouseLogger started.")

    def stop(self):
        self.running = False
        if self.listener:
            self.listener.stop()
        if self.file:
            self.file.close()
        print("MouseLogger stopped.")
