from setuptools import setup
import os

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="thesis-workflow-agent",
    version="1.0.0",
    author="曾金昌",
    description="基于Word COM接口的学术论文自动化工作流系统",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=["thesis_workflow_agent"],
    package_dir={"thesis_workflow_agent": "scripts"},
    install_requires=[
        "pywin32>=305",
        "python-docx>=1.1.0",
        "PyYAML>=6.0",
    ],
    python_requires=">=3.8",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Microsoft :: Windows",
        "Topic :: Text Processing",
        "Topic :: Office/Business",
        "Topic :: Education",
    ],
    keywords="word automation thesis academic paper formatting",
    entry_points={
        "console_scripts": [
            "thesis-workflow=thesis_workflow_agent.cli_interface:main",
        ],
    },
)