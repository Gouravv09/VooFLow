import whisper

# Load whisper model
model = whisper.load_model("small")

def transcribe_audio(audio_file):
    result = model.transcribe(
        audio_file, 
        fp16 = False
    )
    return result["text"]


