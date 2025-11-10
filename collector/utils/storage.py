"""
Storage manager utility.
Handles data file naming, directory structure, and saving files in correct formats.
"""

import os
import datetime

class StorageManager:
    def __init__(self, base_path, os_name, desktop_env):
        self.base_path = base_path
        self.os_name = os_name
        self.desktop_env = desktop_env

    def get_session_dir(self):
        date_str = datetime.datetime.now().strftime("%Y-%m-%d")
        session_dir = os.path.join(self.base_path, f"{self.os_name}-{self.desktop_env}", date_str)
        os.makedirs(session_dir, exist_ok=True)
        return session_dir

    def save_file(self, filename, data, mode="wb"):
        session_dir = self.get_session_dir()
        file_path = os.path.join(session_dir, filename)
        with open(file_path, mode) as f:
            f.write(data)
        return file_path
