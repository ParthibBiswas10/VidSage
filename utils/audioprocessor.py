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
        "quiet": False,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info).replace(".webm", ".wav").replace(".m4a", ".wav")
    return filename
data=downloads_youtube_audio("https://youtu.be/AlnHNi0hdO0?si=ufNxTRGRFnO3gis2")

def convert_wav(input_path:str)->str:
    output_path=os.path.splitext(input_path)[0]+"_converted.wav"
    audio=AudioSegment.from_file(input_path)
    audio=audio.set_channels(1).set_frame_rate(16000)
    audio.export(output_path,format="wav")
    return output_path
convert_wav(data)