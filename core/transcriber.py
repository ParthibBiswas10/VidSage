import whisper
import os
whisper_model=os.getenv("whisper_model","small")

_model=None

def load_model():
    global _model
    if _model is None:
        print(f"Loading Whisper model '{whisper_model}'...", flush=True)
        _model=whisper.load_model(whisper_model)
        print("Whisper Model loaded successfully", flush=True)

    return _model

def transcribe_chunk(chunk_path:str, translate:bool=False)->str:
    model=load_model()
    task="translate" if translate else "transcribe"
    print(f"Starting Whisper transcription: {chunk_path}", flush=True)
    result=model.transcribe(
        chunk_path,
        task=task,
        fp16=False,
        verbose=True,
    )
    return result["text"].strip()

def transcribe_all(chunks:list, iptranslate:bool=False)->str:
    result=""
    for i,chunk in enumerate(chunks):
        print(f"Transcribing chunk {i+1}/{len(chunks)}...", flush=True)
        text=transcribe_chunk(chunk,translate=iptranslate)
        result+=text+" "
        print(f"Chunk {i+1} completed.", flush=True)
    
    print("Transcription completed !!")
    return result
