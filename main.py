
from transcriber import transcribe_audio
import sounddevice as sd
from scipy.io.wavfile import write
import keyboard
import numpy as np

# Audio settings
sample_rate = 44100
audio_chunks = []

def audio_callback(indata, frames, time, status):
    if status:
        print(status)

    audio_chunks.append(indata.copy())


print("Press SPACE to start recording")
keyboard.wait("space")

print("Recording started...")

# Start continuous microphone recording
with sd.InputStream(
    samplerate=sample_rate,
    channels=1,
    callback=audio_callback
):
    print("Press SPACE again to stop recording")
    keyboard.wait("space")

# Combine recorded audio chunks
audio = np.concatenate(audio_chunks, axis=0)

print("Recording stopped!")

# Save audio
write("recording_saved.wav", sample_rate, audio)

print("Transcribing audio...")
text = transcribe_audio("recording_saved.wav")

print("\nYour transcription:")
print(text)
