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
        self._session_dir_cache = None
        self._session_timestamp = None

    def get_session_dir(self):
        """
        Returns the session directory path, using a cached timestamp for consistency.
        The timestamp is generated only once per instance and reused for all file paths.
        """
        if self._session_dir_cache is not None:
            return self._session_dir_cache
        # 以当前时间戳（精确到秒）作为目录唯一标识
        self._session_timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        session_dir = os.path.join(
            self.base_path,
            f"{self.os_name}-{self.desktop_env}/{self._session_timestamp}"
        )
        os.makedirs(session_dir, exist_ok=True)
        self._session_dir_cache = session_dir
        return session_dir

    def get_screen_file_path(self, ext="mp4"):
        """
        Returns the file path for a screen recording file, using the session directory timestamp.
        """
        session_dir = self.get_session_dir()
        filename = f"screen_{self._session_timestamp}.{ext}"
        return os.path.join(session_dir, filename)

    def save_file(self, filename, data, mode="wb"):
        session_dir = self.get_session_dir()
        file_path = os.path.join(session_dir, filename)
        with open(file_path, mode) as f:
            f.write(data)
        return file_path
