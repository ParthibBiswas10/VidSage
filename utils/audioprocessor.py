import yt_dlp
import imageio_ffmpeg
from pydub import AudioSegment
import os

DOWNLOAD_DIR=r"D:\CodeWithParthib\VidSage\downloads"
os.makedirs(DOWNLOAD_DIR,exist_ok=True)
def downloads_youtube_audio(url:str)->str:
    output_path=os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")
    ydl_opts={
        "format": "bestaudio/best",
        "outtmpl":output_path,
        "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(),
        "postprocessors":[
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192"
            },
        ],
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info).replace(".webm", ".wav").replace(".m4a", ".wav")
    return filename