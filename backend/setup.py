from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="flowstate",
    version="0.1.0",
    author="FlowState Team",
    author_email="team@flowstate.app",
    description="A desktop journal bot that tracks and analyzes user activities",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/flowstate",
    packages=find_packages(exclude=["tests", "*.tests", "*.tests.*", "tests.*"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Office/Business :: Scheduling",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: MacOS :: MacOS X",
    ],
    python_requires=">=3.9",
    install_requires=[
        "Pillow>=10.0.0",
        "pytesseract>=0.3.10",
        "requests>=2.31.0",
        "sqlalchemy>=2.0.0",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0",
        "pyobjc-core>=9.0",
        "pyobjc-framework-Cocoa>=9.0",
        "pyobjc-framework-Quartz>=9.0",
        "colorlog>=6.7.0",
        "python-json-logger>=2.0.0",
        "click>=8.1.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "pytest-mock>=3.11.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
            "isort>=5.12.0",
        ],
        "ui-qt": [
            "pyqt5>=5.15.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "flowstate=main.app:main",
        ],
    },
)
