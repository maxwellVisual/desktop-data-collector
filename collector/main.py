import os
import sys
import yaml
from collector.utils.labeling import detect_os_desktop

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.yaml")

def load_config():
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)

def main():
    config = load_config()
    os_name, desktop_env = detect_os_desktop()
    print(f"Starting Data Collector Service on {os_name} / {desktop_env}")
    print("Loaded config:", config)

    # Prepare labeler and storage manager
    labeler = {"os": os_name, "desktop_env": desktop_env}
    from collector.utils.storage import StorageManager
    storage = StorageManager(config["storage_path"], os_name, desktop_env)

    # Initialize and start KeyboardLogger if enabled
    keyboard_logger = None
    mouse_logger = None
    audio_capture = None
    screen_capture = None
    # system_logger = None
    if config["modules"].get("keyboard", False):
        from collector.modules.keyboard import KeyboardLogger
        keyboard_logger = KeyboardLogger(config, labeler, storage)
        keyboard_logger.start()
        print("Keyboard input logging started.")

    # Initialize and start MouseLogger if enabled
    if config["modules"].get("mouse", False):
        from collector.modules.mouse import MouseLogger
        mouse_logger = MouseLogger(config, labeler, storage)
        mouse_logger.start()
        print("Mouse input logging started.")

    # Initialize and start AudioCapture if enabled
    if config["modules"].get("audio", False):
        try:
            from collector.modules.audio import AudioCapture
            audio_capture = AudioCapture(config, labeler, storage)
            audio_capture.start()
            print("Audio capture started.")
        except Exception as e:
            print(f"Audio capture module failed to start: {e}")
            print("Please ensure libportaudio is installed and compatible. On Linux, try:")
            print("  sudo apt-get install libportaudio2")
            print("If you see a GLIBCXX error, update your system's libstdc++ (g++ runtime).")
            audio_capture = None

    # Initialize and start ScreenCapture if enabled
    if config["modules"].get("screen", False):
        from collector.modules.screen import ScreenCapture
        screen_capture = ScreenCapture(config, labeler, storage)
        screen_capture.start()
        print("Screen capture started.")

    # # Initialize and start SystemLogger if enabled
    # if config["modules"].get("system", False):
    #     from collector.modules.system import SystemLogger
    #     system_logger = SystemLogger(config, labeler, storage)
    #     system_logger.start()
    #     print("System logging started.")

    try:
        # Keep the service running
        while True:
            pass
    except KeyboardInterrupt:
        pass
    print("Shutting down service...")
    if keyboard_logger:
        keyboard_logger.stop()
    if mouse_logger:
        mouse_logger.stop()
    if audio_capture:
        audio_capture.stop()
    if screen_capture:
        screen_capture.stop()
    # if system_logger:
    #     system_logger.stop()

if __name__ == "__main__":
    main()
