# Cross-Platform Data Collector Background Service

## Overview

This project is a background service for collecting user input and system response data for AI model training. It supports Windows, Linux, and macOS, and major desktop environments (Windows, GTK, Qt, Mac). All users have knowingly accepted data collection.

## Features

- **Screen & Audio Capture (via OBS Studio)**: Records desktop video and system audio in mp4 format using OBS Studio (supports Windows, macOS, Linux, X11, Wayland).
- **Keyboard Input**: Logs key events in jsonl format.
- **Mouse Input**: Logs mouse events in jsonl format.
- **System Response Information**: Captures system events in jsonl format.
- **Labeling**: All data is labeled with source OS, desktop environment, and additional metadata.
- **Extensible**: Easily add new input sources and metadata fields.
- **Configurable**: Enable/disable modules, set storage paths, and configure options via config file.

## Project Structure

```
collector/
  main.py           # Entry point for the background service
  config.yaml       # Configuration file
  modules/
    screen.py       # Screen capture logic
    audio.py        # Audio capture logic
    keyboard.py     # Keyboard input logger
    mouse.py        # Mouse input logger
    system.py       # System response logger
  utils/
    labeling.py     # OS/desktop environment detection and labeling
    storage.py      # Data storage management
requirements.txt    # Python dependencies
README.md           # Project documentation
```

## Getting Started

1. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

2. **Install OBS Studio:**
   - Download and install OBS Studio from [obsproject.com](https://obsproject.com/).
   - Ensure the obs-websocket plugin is enabled (bundled with OBS 28+).
   - Start OBS Studio and enable the WebSocket server (default port 4455).

3. **Configure OBS connection:**
   - Edit `collector/config.yaml` to set OBS host, port, and password if needed.

4. **Configure other options:**
   - Edit `collector/config.yaml` to enable/disable modules and set storage paths.

5. **Run the service:**
   ```
   python collector/main.py
   ```

## Output Formats

- **Visual & Audio Data**: mp4 (via OBS Studio)
- **Other Data**: jsonl

## Data Labeling

Each data file is labeled with:
- OS (windows/linux/macos)
- Desktop environment (windows/gtk/qt/mac)
- Timestamp/session ID
- Additional metadata (user, app, window, etc.)

## OBS Studio Integration

- OBS Studio is required for screen and audio recording.
- The service connects to OBS via WebSocket to start/stop recordings.
- Configure OBS connection in `collector/config.yaml`:
  ```yaml
  obs:
    host: "localhost"
    port: 4455
    password: ""
  ```

## License

Internal use only.
