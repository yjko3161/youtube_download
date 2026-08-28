# YouTube Video Downloader

A simple and configurable YouTube video downloader with a GUI, built using Python and PyQt6.

## Features
- **GUI Interface**: Easy to use graphical interface for managing downloads.
- **Batch Download**: Support for downloading multiple videos at once.
- **Configurable**: Select download location and see real-time progress.
- **Virtual Environment**: Comes with a setup script to manage dependencies isolated from your system.

## Prerequisites
- Python 3.8 or higher installed on your system.

## Installation & Setup

1. **Clone or Download** this repository.
2. **Run the Setup Script**:
   Double-click `setup_env.bat` file.
   
   Or run from command line:
   ```cmd
   setup_env.bat
   ```
   
   This script will:
   - Create a virtual environment (`venv`).
   - Install all necessary dependencies (`yt-dlp`, `PyQt6`).

## How to Run

**Important**: You must run the application using the Python from the virtual environment.

### method 1: Using Command Line
```cmd
venv\Scripts\python gui_main.py
```

### Method 2: Create a Run Script (Optional)
You can create a `run.bat` file with the following content for easy launching:
```bat
@echo off
call venv\Scripts\activate
python gui_main.py
pause
```

## Standalone Executable (Windows)

A prebuilt single-file executable is at `dist\YouTubeDownloader.exe`.
Copy it anywhere and double-click it. No Python and no separate ffmpeg
install are needed - both are bundled inside.

Requires Windows 10 version 1903 or newer (Qt reads `icuuc.dll` from
the system, which older builds of Windows do not ship).

### Rebuilding the executable

```cmd
setup_env.bat
build_exe.bat
```

`build_exe.bat` installs PyInstaller, downloads `bin\ffmpeg.exe` if it is
missing, and writes `dist\YouTubeDownloader.exe` using `YouTubeDownloader.spec`.

## Usage

1. **Enter URLs**: Paste one or more YouTube Video URLs into the text area (one URL per line).
2. **Select Save Folder**: Click "Select Folder" to choose where to save the downloaded videos. Default is the current folder.
3. **Start Download**: Click the "Start Download" button.
4. **Wait**: Progress bars will show the status of each download.

## Troubleshooting

- **`ModuleNotFoundError: No module named 'yt_dlp'`**:
  This means you are not using the virtual environment. Make sure to run with `venv\Scripts\python` or activate the venv first.

- **`ffmpeg` Warning**:
  If you see warnings about merging formats or missing ffmpeg, install [FFmpeg](https://ffmpeg.org/download.html) and add it to your system PATH. This allows for higher quality video+audio merging. By default, this tool uses the 'best' single file format available to avoid this requirement.
