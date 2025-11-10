from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="collector",
    version="0.1.0",
    author="Your Name",
    description="Cross-Platform Data Collector Background Service",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    install_requires=[
        "ffmpeg-python",
        "pynput",
        "sounddevice",
        "platformdirs",
        "psutil",
        "PyYAML",
        "obs-websocket-py"
    ],
    include_package_data=True,
    python_requires=">=3.7",
    entry_points={
        "console_scripts": [
            "oshive-collector=collector.main:main"
        ]
    },
)
