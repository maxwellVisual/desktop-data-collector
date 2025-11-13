"""
Screen capture module.
Cross-platform screen recording using ffmpeg, saves output as mp4.
Unified with other modules (start/stop, storage, metadata).
"""

import subprocess
import datetime
import os
import json
import platform
import signal

class ScreenCapture:
    def __init__(self, config, labeler, storage, duration=None):
        self.config = config
        self.labeler = labeler
        self.storage = storage
        self.proc = None
        self.output_path = None
        self.meta_path = None
        self.duration = duration  # Optional: max seconds to record

    def _build_ffmpeg_cmd(self, output_path):
        system = platform.system().lower()
        framerate = self.config.get("screen_framerate", 30)
        # Default: full screen, main monitor
        if system == "windows":
            # Windows: gdigrab
            return [
                "ffmpeg", "-y", "-f", "gdigrab", "-framerate", str(framerate),
                "-i", "desktop", "-vcodec", "libx264", "-preset", "ultrafast",
                "-pix_fmt", "yuv420p", output_path
            ]
        elif system == "darwin":
            # macOS: avfoundation, screen index 1
            return [
                "ffmpeg", "-y", "-f", "avfoundation", "-framerate", str(framerate),
                "-i", "1", "-vcodec", "libx264", "-preset", "ultrafast",
                "-pix_fmt", "yuv420p", output_path
            ]
        elif system == "linux":
            # Linux: Use PipeWire for Wayland, otherwise X11
            if os.environ.get("WAYLAND_DISPLAY"):
                # Wayland session detected, use PipeWire
                # PipeWire source can be omitted for default screen capture
                cmd = [
                    "sudo", "ffmpeg", "-f", "alsa", "-device", "/dev/dri/card1", 
                    "-f", "kmsgrab", "-i", "/dev/zero", 
                    "-framerate", str(framerate),
                    "-vf", "hwmap=derive_device=vaapi,crop=x=0:y=0:w=2560:h=1600,scale_vaapi=1440:900:nv12", 
                    "-c:v", "h264_vaapi", "-y", "-pix_fmt", "yuv420p", output_path
                    # "ffmpeg", "-y", "-f", "pipewire", "-framerate", str(framerate),
                    # "-i", "", "-vcodec", "libx264", "-preset", "ultrafast",
                    #, output_path
                ]
                return cmd
            else:
                # X11 session
                display = os.environ.get("DISPLAY", ":0.0")
                geometry = self.config.get("screen_geometry")  # e.g. "1920x1080"
                input_str = f"{display}"
                cmd = [
                    "ffmpeg", "-y", "-f", "x11grab", "-framerate", str(framerate),
                    "-i", input_str, "-vcodec", "libx264", "-preset", "ultrafast",
                    "-pix_fmt", "yuv420p"
                ]
                if geometry:
                    cmd.insert(5, "-video_size")
                    cmd.insert(6, geometry)
                cmd.append(output_path)
                return cmd
        else:
            raise RuntimeError("Unsupported OS for ffmpeg screen capture")

    def start(self):
        if self.proc is not None:
            print("ScreenCapture: already recording.")
            return
        # Use storage to get output path (with OS/DE labels and cached timestamp)
        # self.output_path = self.storage.get_screen_file_path(ext="mp4")
        self.output_path = os.path.join(self.storage.get_session_dir(), f"screen.mp4")
        ffmpeg_cmd = self._build_ffmpeg_cmd(self.output_path)
        print(f"ScreenCapture: starting ffmpeg with command: {' '.join(ffmpeg_cmd)}")
        # Redirect ffmpeg stderr to a log file for debugging
        self.ffmpeg_log_path = self.output_path + ".ffmpeg.log"
        self.ffmpeg_log_file = open(self.ffmpeg_log_path, "w", encoding="utf-8")
        self.proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=self.ffmpeg_log_file, restore_signals=False)
        # Write initial metadata
        self.meta_path = self.output_path + ".json"
        meta = {
            "os": self.labeler.get("os"),
            "desktop_env": self.labeler.get("desktop_env"),
            "timestamp": getattr(self.storage, "_session_timestamp", None),
            "ffmpeg_cmd": ffmpeg_cmd,
            "output_path": self.output_path,
            "status": "recording"
        }
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f)
        print(f"ScreenCapture: recording started, output: {self.output_path}")

    def stop(self):
        if self.proc is None:
            print("ScreenCapture: not recording.")
            return
        print("ScreenCapture: stopping ffmpeg process...")
        # Terminate ffmpeg process
        # self.proc.communicate(b"q")
        # self.proc.stdin.write(b'q\n')
        # self.proc.stdin.flush()
        # self.proc.stdin.close()
        # if platform.system().lower() == "windows":
        #     self.proc.terminate()
        # else:
            # self.proc.send_signal(signal.SIGINT)
        try:
            # Wait longer for ffmpeg to finalize the mp4 file
            self.proc.wait(timeout=30000)
        except Exception as e:
            print("ScreenCapture: ffmpeg did not exit after SIGINT, sending SIGTERM...")
            try:
                self.proc.terminate()
                self.proc.wait(timeout=10)
            except Exception:
                print("ScreenCapture: ffmpeg did not exit after SIGTERM, sending SIGKILL...")
                self.proc.kill()
        # Close ffmpeg log file
        if hasattr(self, "ffmpeg_log_file") and self.ffmpeg_log_file:
            self.ffmpeg_log_file.close()
        # Check ffmpeg exit code and log if not zero
        if self.proc and self.proc.returncode is not None and self.proc.returncode != 0:
            print(f"ScreenCapture: ffmpeg exited with code {self.proc.returncode}. See log: {self.ffmpeg_log_path}")
        self.proc = None
        # Update metadata
        if self.meta_path and os.path.exists(self.meta_path):
            with open(self.meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            meta["status"] = "finished"
            meta["end_time"] = datetime.datetime.now().isoformat()
            with open(self.meta_path, "w", encoding="utf-8") as f:
                json.dump(meta, f)
        print(f"ScreenCapture: recording stopped, output: {self.output_path}")

        # Validate output mp4 file with ffprobe
        try:
            ffprobe_cmd = [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", self.output_path
            ]
            result = subprocess.run(ffprobe_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if result.returncode != 0:
                print(f"ScreenCapture: ffprobe failed, video may be corrupted. Attempting to fix with ffmpeg remux...")
                fixed_path = self.output_path + ".fixed.mp4"
                remux_cmd = [
                    "ffmpeg", "-y", "-i", self.output_path, "-c", "copy", "-movflags", "faststart", fixed_path
                ]
                remux_result = subprocess.run(remux_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                if remux_result.returncode == 0 and os.path.exists(fixed_path):
                    os.replace(fixed_path, self.output_path)
                    print(f"ScreenCapture: mp4 file fixed and replaced: {self.output_path}")
                else:
                    print(f"ScreenCapture: ffmpeg remux failed, see log for details.")
            else:
                print(f"ScreenCapture: mp4 file validated by ffprobe.")
        except Exception as e:
            print(f"ScreenCapture: error validating/fixing mp4 file: {e}")
