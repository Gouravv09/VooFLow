
import whisper
import torch

# Model is initially unloaded
model = None


def get_model():
    global model

    if model is None:
        print("Loading Whisper model...", flush=True)

        model = whisper.load_model("small")

        print("Whisper model loaded.", flush=True)

    return model


def transcribe_audio(audio_file):

    whisper_model = get_model()

    result = whisper_model.transcribe(
        audio_file,
        fp16=False,
        temperature=0,
        condition_on_previous_text=False
    )

    return result["text"]
