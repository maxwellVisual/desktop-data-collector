# desktop-data-collector

## Project Overview
desktop-data-collector is a cross-platform data collection service designed for gathering data to train desktop-level transformer models and fine-tune desktop agents. It supports collecting various input and environment information such as keyboard, mouse, audio, and screen. The project adopts a modular design, allowing users to flexibly enable or disable each collection module via configuration files. All collected data is stored locally in a specified directory for easy analysis and processing.

## Features & Modules
- **Keyboard Collection (KeyboardLogger)**  
  Records all keyboard events (press/release) and saves them as jsonl files, including event type, key, timestamp, operating system, desktop environment, and metadata.

- **Mouse Collection (MouseLogger)**  
  Records mouse movement, clicks, and scroll events, saved as jsonl files, including event type, position, button, scroll distance, timestamp, operating system, desktop environment, and metadata.

- **Audio Collection (AudioCapture)**  
  Records system audio (default: microphone) in 60-second chunks, saved as mp3 files, with accompanying json metadata files containing operating system, desktop environment, timestamp, and metadata. Depends on sounddevice, soundfile, and ffmpeg.

- **Screen Collection (ScreenCapture)**  
  Uses ffmpeg for cross-platform screen recording, saved as mp4 files, with json metadata files containing operating system, desktop environment, timestamp, ffmpeg command, etc. Supports Windows, macOS, and Linux (Wayland/X11).

## Installation

### Dependencies
1. Python 3.7 or above.
2. The following system dependencies are required:
   - **ffmpeg** (for screen and audio collection)
   - **ffprobe** (for screen recording validation)
   - **libportaudio2** (Linux audio collection, `sudo apt-get install libportaudio2`)
   - **g++/libstdc++** (Some Linux distributions may require updates for audio collection support)

### Install via pip
```bash
pip install git+https://github.com/maxwellVisual/desktop-data-collector
```

### Manual Installation
```bash
git clone https://github.com/maxwellVisual/desktop-data-collector
cd desktop-data-collector
pip install -r requirements.txt
pip install -e .
```

## Configuration

Edit `collector/config.yaml` to enable/disable modules and set the storage path as needed. Example:
```yaml
modules:
  screen: true
  audio: true
  keyboard: true
  mouse: true
  system: true
storage_path: "./data"
metadata:
  additional_info: ""
```

## Usage

Run the main program from the project root:
```bash
python -m collector.main
```
or
```bash
python collector/main.py
```

## Data Storage

- All collected data is stored in the directory specified by `storage_path` (default: `./data`).
- Keyboard and mouse data are saved in jsonl format; audio in mp3+json; screen in mp4+json.
- Each data entry includes operating system, desktop environment, timestamp, and optional metadata for further analysis.

## Notes

- Screen recording requires ffmpeg to be installed and properly configured. On Linux, distinguish between X11 and Wayland environments.
- Audio collection requires libportaudio2 (Linux) and ffmpeg.
- Some modules may require administrator privileges (e.g., PipeWire screen capture).
- If you encounter GLIBCXX-related errors, please update your system's g++/libstdc++.

## Contributing & Feedback

Feel free to submit issues or pull requests to improve features or fix bugs.
