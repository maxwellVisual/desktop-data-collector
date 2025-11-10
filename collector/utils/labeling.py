import sys
import os
import platform

def detect_os_desktop():
    # Detect OS
    os_name = platform.system().lower()
    # Detect desktop environment
    if os_name == "windows":
        desktop_env = "windows"
    elif os_name == "darwin":
        desktop_env = "mac"
    elif os_name == "linux":
        # Try to detect desktop environment
        desktop_env = os.environ.get("XDG_CURRENT_DESKTOP") or os.environ.get("DESKTOP_SESSION") or "unknown"
        # Normalize common DEs
        if "gnome" in desktop_env.lower():
            desktop_env = "gtk"
        elif "kde" in desktop_env.lower():
            desktop_env = "qt"
        elif "xfce" in desktop_env.lower():
            desktop_env = "gtk"
        elif "lxqt" in desktop_env.lower():
            desktop_env = "qt"
        elif "mate" in desktop_env.lower():
            desktop_env = "gtk"
        elif "cinnamon" in desktop_env.lower():
            desktop_env = "gtk"
        elif "deepin" in desktop_env.lower():
            desktop_env = "qt"
    else:
        desktop_env = "unknown"
    return os_name, desktop_env
