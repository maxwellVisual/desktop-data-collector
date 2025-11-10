"""
Screen capture module.
Handles desktop video (and audio) recording via OBS Studio and saves output as mp4.

Requires OBS Studio running with obs-websocket enabled.
"""

import threading
import datetime
import os
import json
from obswebsocket import obsws, requests

import asyncio
from obswebsocket import obsws, requests, events
import logging

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OBSRecordController:
    def __init__(self, host='localhost', port=4455, password=None):
        """
        初始化OBS录屏控制器

        Args:
            host: OBS WebSocket服务器地址
            port: OBS WebSocket服务器端口
            password: 连接密码（如果设置了的话）
        """
        self.host = host
        self.port = port
        self.password = password
        self.client = None
        self.is_recording = False

    def connect(self):
        """连接到OBS WebSocket服务器"""
        try:
            self.client = obsws(self.host, self.port, self.password)
            self.client.connect()
            logger.info(f"成功连接到OBS WebSocket ({self.host}:{self.port})")
            return True
        except Exception as e:
            logger.error(f"连接OBS WebSocket失败: {e}")
            return False

    def disconnect(self):
        """断开与OBS WebSocket服务器的连接"""
        if self.client:
            self.client.disconnect()
            logger.info("已断开OBS WebSocket连接")

    def start_recording(self, filename=None):
        """
        开始录屏

        Args:
            filename: 可选，指定录屏文件名

        Returns:
            bool: 是否成功开始录屏
        """
        # try:
        if not self.client:
            if not self.connect():
                return False

        # 如果指定了文件名，设置录屏文件路径
        if filename:
            response = self.client.call(requests.SetFilenameFormatting(filename=filename))
            if not response.status:
                logger.warning(f"设置文件名失败: {response.data()}")

        # 开始录屏
        response = self.client.call(requests.StartRecord())

        if response.status:
            self.is_recording = True
            logger.info("录屏已开始")
            return True
        else:
            logger.error("开始录屏失败", response)
            return False

        # except Exception as e:
        #     logger.error(f"开始录屏时发生错误: {e}")
        #     return False

    def stop_recording(self):
        """
        停止录屏

        Returns:
            bool: 是否成功停止录屏
        """
        try:
            if not self.client:
                logger.error("未连接到OBS WebSocket")
                return False

            response = self.client.call(requests.StopRecord())

            if response.status:
                self.is_recording = False
                logger.info("录屏已停止")
                return True
            else:
                logger.error("停止录屏失败")
                return False

        except Exception as e:
            logger.error(f"停止录屏时发生错误: {e}")
            return False

    def get_recording_status(self):
        """
        获取录屏状态

        Returns:
            dict: 录屏状态信息
        """
        try:
            if not self.client:
                return {"connected": False, "recording": False}

            status_response = self.client.call(requests.GetRecordStatus())

            return {
                "connected": True,
                "recording": status_response.datain.get('outputActive', False),
                "paused": status_response.datain.get('outputPaused', False),
                "timecode": status_response.datain.get('outputTimecode', '00:00:00'),
                "duration": status_response.datain.get('outputDuration', 0)
            }
        except Exception as e:
            logger.error(f"获取录屏状态失败: {e}")
            return {"connected": False, "recording": False}

    def pause_recording(self):
        """暂停录屏"""
        try:
            if not self.client:
                return False

            response = self.client.call(requests.PauseRecord())
            return response.status
        except Exception as e:
            logger.error(f"暂停录屏失败: {e}")
            return False

    def resume_recording(self):
        """恢复录屏"""
        try:
            if not self.client:
                return False

            response = self.client.call(requests.ResumeRecord())
            return response.status
        except Exception as e:
            logger.error(f"恢复录屏失败: {e}")
            return False

# # 异步版本（如果需要）
# class AsyncOBSRecordController:
#     def __init__(self, host='localhost', port=4455, password=None):
#         self.host = host
#         self.port = port
#         self.password = password
#         self.client = None

#     async def connect(self):
#         """异步连接"""
#         loop = asyncio.get_event_loop()
#         try:
#             self.client = obsws(self.host, self.port, self.password)
#             await loop.run_in_executor(None, self.client.connect)
#             logger.info(f"成功连接到OBS WebSocket")
#             return True
#         except Exception as e:
#             logger.error(f"连接失败: {e}")
#             return False

#     async def start_recording(self, filename=None):
#         """异步开始录屏"""
#         loop = asyncio.get_event_loop()
#         try:
#             if not self.client:
#                 await self.connect()

#             if filename:
#                 response = await loop.run_in_executor(
#                     None,
#                     lambda: self.client.call(requests.SetFilenameFormatting(filename=filename))
#                 )

#             response = await loop.run_in_executor(
#                 None,
#                 lambda: self.client.call(requests.StartRecord())
#             )
#             return response.status
#         except Exception as e:
#             logger.error(f"开始录屏失败: {e}")
#             raise e

#     async def stop_recording(self):
#         """异步停止录屏"""
#         loop = asyncio.get_event_loop()
#         try:
#             response = await loop.run_in_executor(
#                 None,
#                 lambda: self.client.call(requests.StopRecord())
#             )
#             return response.status
#         except Exception as e:
#             logger.error(f"停止录屏失败: {e}")
#             return False

# # 使用示例
# def main():
#     # 创建录屏控制器实例
#     # 如果没有设置密码，可以省略password参数
#     obs_controller = OBSRecordController(
#         host='localhost',
#         port=4455,
#         password='your_password_here'  # 如果OBS设置了WebSocket密码的话
#     )

#     try:
#         # 检查连接
#         if not obs_controller.connect():
#             print("无法连接到OBS，请确保：")
#             print("1. OBS Studio 正在运行")
#             print("2. 已安装并启用 obs-websocket 插件")
#             print("3. WebSocket服务器设置正确")
#             return

#         # 检查录屏状态
#         status = obs_controller.get_recording_status()
#         print(f"当前录屏状态: {status}")

#         # 开始录屏（可以指定文件名）
#         print("开始录屏...")
#         if obs_controller.start_recording("my_recording"):
#             print("录屏开始成功！")

#             # 模拟录屏一段时间
#             input("按Enter键停止录屏...")

#             # 停止录屏
#             print("停止录屏...")
#             if obs_controller.stop_recording():
#                 print("录屏停止成功！")
#             else:
#                 print("停止录屏失败")
#         else:
#             print("开始录屏失败")

#     except KeyboardInterrupt:
#         print("\n用户中断")
#     # except Exception as e:
#     #     print(f"发生错误: {e}")
#     finally:
#         # 断开连接
#         obs_controller.disconnect()

class ScreenCapture:
    def __init__(self, config, labeler, storage, duration=60):
        self.config = config
        self.labeler = labeler
        self.storage = storage
        self.duration = duration  # seconds per segment

        # OBS connection details from config.yaml
        obs_cfg = config.get("obs", {})
        self.obs_host = obs_cfg.get("host", "localhost")
        self.obs_port = obs_cfg.get("port", 4455)
        self.obs_password = obs_cfg.get("password", "")
        self.obs_recording_dir = obs_cfg.get("recording_directory", "./data")

        self.obs_controller = OBSRecordController(
            host=self.obs_host,
            port=self.obs_port,
            password=self.obs_password
        )
        self.recording_filename = None
        self.recording_timestamp = None
        self.is_recording = False

    def start(self):
        if self.is_recording:
            print("ScreenCapture: already recording.")
            return
        # Start OBS recording with a unique filename
        self.recording_timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        self.recording_filename = f"screen_{self.recording_timestamp}.mp4"
        abs_dir = os.path.abspath(self.obs_recording_dir)
        print(f"ScreenCapture: setting OBS recording directory to {abs_dir}")
        self.obs_controller.connect()
        # Set the recording directory using SetRecordDirectory
        # response = self.obs_controller.client.call(requests.SetRecordDirectory(abs_dir))
        response = self.obs_controller.client.call(requests.SetProfileParameter(parameterCategory= 'SimpleOutput', parameterName= 'FilePath', parameterValue= abs_dir ))
        if not response.status:
            print(f"ScreenCapture: failed to set recording directory: {abs_dir}")
        else:
            print(f"ScreenCapture: recording directory set to {abs_dir}")
        # Start recording (let OBS use its default filename)
        started = self.obs_controller.start_recording()
        if started:
            self.is_recording = True
            print("ScreenCapture: recording started.")
        else:
            print("ScreenCapture: failed to start recording.")

    def stop(self):
        if not self.is_recording:
            print("ScreenCapture: not recording.")
            return
        print("ScreenCapture: stopping recording...")
        self.obs_controller.stop_recording()
        # Wait for file to appear in the recording directory
        rec_path = os.path.join(os.path.abspath(self.obs_recording_dir), self.recording_filename)
        # for _ in range(30):
        if os.path.exists(rec_path):
            print(f"OBS recording file found: {rec_path}")
            # Move/copy to storage directory
            output_path = self.storage.save_file(os.path.basename(rec_path), b"", mode="wb")
            print(f"Screen recording copied to: {output_path}")
            with open(rec_path, "rb") as src, open(output_path, "wb") as dst:
                dst.write(src.read())
            # Save metadata
            meta = {
                "os": self.labeler["os"],
                "desktop_env": self.labeler["desktop_env"],
                "timestamp": self.recording_timestamp,
                "source": "obs",
                "metadata": self.config.get("metadata", {})
            }
            with open(output_path + ".json", "w", encoding="utf-8") as meta_file:
                json.dump(meta, meta_file)
                # break
            # import time
            # time.sleep(1)
        else:
            print(f"OBS recording file not found in {self.obs_recording_dir}.")
        self.is_recording = False
        print("ScreenCapture: recording stopped.")
