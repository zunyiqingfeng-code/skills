from setuptools import setup
import os

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="vision-analyzer",
    version="1.0.0",
    author="曾金昌",
    description="基于Qwen-VL的自动图片分析系统，为OpenCode提供视觉能力",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=["vision_analyzer"],
    package_dir={"vision_analyzer": "."},
    install_requires=[
        "openai>=1.12.0",
        "httpx>=0.25.0",
        "Pillow>=10.0.0",
    ],
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Multimedia :: Graphics :: Viewers",
        "Topic :: Scientific/Engineering :: Image Recognition",
        "Topic :: Artificial Intelligence",
    ],
    keywords="image analysis vision qwen-vl opencode automation",
    entry_points={
        "console_scripts": [
            "vision-analyzer=vision_analyzer.vision_helper:cli_main",
        ],
    },
)