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


def chunk_audio(wav_path:str,chunk_min:int=10)->list:
    audio=AudioSegment(wav_path)
    interval=10*60*1000; #chunk in ms, it fix the interval
    chunks=[]
    i=0;
    for start in range(0,len(audio),interval):
        chunk=audio[start:start+interval]
        chunk_path=f"{wav_path}_chunk{i}.wav"
        chunk.export(chunk_path,format="wav")
         
         #chunk.export() takes the audio slice that’s currently in memory and saves it as a real file on your disk.

         chunks.append(chunk_path)


