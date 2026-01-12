import yt_dlp
import json
import os

def download_videos(config_path='config.json'):
    if not os.path.exists(config_path):
        print(f"Config file not found: {config_path}")
        return

    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    for item in config.get('downloads', []):
        url = item.get('url')
        name = item.get('name', 'Unknown')
        options = item.get('options', {})
        
        # Ensure outtmpl is set if not provided in config to prevent default behavior
        if 'outtmpl' not in options:
             options['outtmpl'] = '%(title)s.%(ext)s'

        print(f"Starting download for: {name} ({url})")
        
        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([url])
                print(f"Successfully downloaded: {name}")
        except Exception as e:
            print(f"Failed to download {name}: {e}")

if __name__ == "__main__":
    download_videos()
