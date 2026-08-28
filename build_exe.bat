@echo off
REM Builds dist\YouTubeDownloader.exe on Windows.
REM Run setup_env.bat first so venv exists.

setlocal

if not exist venv\Scripts\python.exe (
    echo venv not found. Run setup_env.bat first.
    exit /b 1
)

echo Installing build tools...
venv\Scripts\python -m pip install --upgrade pyinstaller
if errorlevel 1 exit /b 1

REM ffmpeg is bundled into the exe so the app can merge video and audio
REM on a machine with no ffmpeg installed.
if not exist bin\ffmpeg.exe (
    echo Downloading ffmpeg...
    if not exist bin mkdir bin
    curl -L -o "%TEMP%\ffmpeg.zip" https://github.com/GyanD/codexffmpeg/releases/download/7.1/ffmpeg-7.1-essentials_build.zip
    if errorlevel 1 exit /b 1
    tar -xf "%TEMP%\ffmpeg.zip" -C "%TEMP%"
    copy "%TEMP%\ffmpeg-7.1-essentials_build\bin\ffmpeg.exe" bin\ffmpeg.exe
    del "%TEMP%\ffmpeg.zip"
)

echo Building...
venv\Scripts\python -m PyInstaller --noconfirm YouTubeDownloader.spec
if errorlevel 1 exit /b 1

echo.
echo Done: dist\YouTubeDownloader.exe
pause
