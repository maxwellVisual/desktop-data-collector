"""
System response logger module.
Logs system events and saves output as jsonl.
"""

import threading
import datetime
import time
import psutil
import json
import platform

class SystemLogger:
    def __init__(self, config, labeler, storage, interval=5):
        self.config = config
        self.labeler = labeler
        self.storage = storage
        self.interval = interval  # seconds between logs
        self.running = False
        self.thread = None
        self.file = None

    def _get_active_window(self):
        os_name = self.labeler["os"]
        try:
            if os_name == "windows":
                import win32gui
                window = win32gui.GetForegroundWindow()
                title = win32gui.GetWindowText(window)
                return title
            elif os_name == "mac":
                from AppKit import NSWorkspace
                active_app = NSWorkspace.sharedWorkspace().activeApplication()
                return active_app.get('NSApplicationName', '')
            elif os_name == "linux":
                # Try xdotool
                import subprocess
                result = subprocess.run(['xdotool', 'getactivewindow', 'getwindowname'], capture_output=True, text=True)
                return result.stdout.strip()
        except Exception:
            return ""
        return ""

    def _log_system_state(self):
        event = {
            "event": "system_state",
            "timestamp": datetime.datetime.now().isoformat(),
            "os": self.labeler["os"],
            "desktop_env": self.labeler["desktop_env"],
            "metadata": self.config.get("metadata", {}),
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "active_window": self._get_active_window()
        }
        self.file.write(json.dumps(event) + "\n")
        self.file.flush()

    def _capture_loop(self):
        while self.running:
            self._log_system_state()
            time.sleep(self.interval)

    def start(self):
        self.running = True
        filename = f"system_{datetime.datetime.now().strftime('%H-%M-%S')}.jsonl"
        self.file = open(self.storage.save_file(filename, b"", mode="wb"), "a", encoding="utf-8")
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()
        print("SystemLogger started.")

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
        if self.file:
            self.file.close()
        print("SystemLogger stopped.")
