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
#data=downloads_youtube_audio("https://youtu.be/1udTNkhaWc8?si=jNudX-Jhmw87J8Gs")

def convert_wav(input_path:str)->str:
    output_path=os.path.splitext(input_path)[0]+"_converted.wav"
    audio=AudioSegment.from_file(input_path)
    audio=audio.set_channels(1).set_frame_rate(16000)
    audio.export(output_path,format="wav")
    return output_path



def chunk_audio(wav_path:str,chunk_min:int=2)->list:
    audio=AudioSegment.from_wav(wav_path)
    interval=chunk_min*60*1000; #chunk in ms, it fix the interval
    chunks=[]
    chunk_dir = os.path.dirname(wav_path)
    base_name = os.path.splitext(os.path.basename(wav_path))[0]

    for i, start in enumerate(range(0,len(audio),interval)):
        chunk=audio[start:start+interval]
        chunk_path=os.path.join(chunk_dir, f"{i}_chunk_{base_name}.wav")
        chunk.export(chunk_path,format="wav")
         
         #chunk.export() takes the audio slice that’s currently in memory and saves it as a real file on your disk.

        chunks.append(chunk_path)
    return chunks

def user_input(source:str)->list:
    if source.startswith("https://") or source.startswith("http://"):
        print("YouTube URL detected ! downloading audio...")
        wav_path=downloads_youtube_audio(source)
    else:
        print("Local File detected ! downloading audio...")
        wav_path=convert_wav(source)
    
    print("chunking in progress...")
    chunks=chunk_audio(wav_path)
    print(f"Audio ready — {len(chunks)} chunk(s) created.")
    return chunks


def main():
    source=input("Provide Link: ")
    chunks=user_input(source)
    print("chunks created !")

if __name__=="__main__":
    main()

