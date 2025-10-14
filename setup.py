#!/usr/bin/env python3
"""
Setup script for ScoreSense Music Analysis System
"""

from setuptools import setup, find_packages
import os

# Read README for long description
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="scoresense",
    version="1.0.0",
    author="ScoreSense Team",
    author_email="scoresense@example.com",
    description="A modular, extensible system for symbolic music analysis and LLM training",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/scoresense/music-analysis",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Multimedia :: Sound/Audio :: Analysis",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "excel": ["openpyxl>=3.0.0"],
        "parquet": ["pyarrow>=5.0.0"],
        "advanced": ["scipy>=1.7.0", "scikit-learn>=1.0.0"],
        "dev": ["pytest>=6.0", "black>=21.0", "flake8>=3.8"],
    },
    entry_points={
        "console_scripts": [
            "scoresense=main:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
