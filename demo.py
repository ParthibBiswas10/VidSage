
import os

import imageio_ffmpeg
import yt_dlp

DOWNLOAD_DIR = os.path.join(os.path.dirname(__file__), "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

url = input("Enter the video URL: ")

options = {
    "format": "bestaudio/best",
    "outtmpl": os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s"),
    "noplaylist": True,
    "quiet": False,
    "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(),
    "postprocessors": [
        {
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }
    ],
}

with yt_dlp.YoutubeDL(options) as ydl:
    ydl.download([url])

print("Download finished!")
