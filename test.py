from utils.audioprocessor import user_input
from core.transcriber import transcribe_all

source=input("Provide Link: ")

chunks=user_input(source)
transcription=transcribe_all(chunks)

print(transcription)
