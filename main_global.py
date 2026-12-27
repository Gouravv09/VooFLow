import time
import queue
import keyboard
import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
from transcriber import transcribe_audio
import pyperclip
import pyautogui 

# ---------------- SETTINGS ----------------

SAMPLE_RATE = 44100
AUDIO_FILE = "recording_saved.wav"
HOTKEY = "ctrl+alt+space"

# ---------------- VARIABLES ----------------

events = queue.Queue()
audio_chunks = []
stream = None
recording = False
last_shortcut_time = 0

# ---------------- MICROPHONE ----------------

def audio_callback(indata, frames, time_info, status):
    if status:
        print("Audio warning:", status)

    audio_chunks.append(indata.copy())


# ---------------- KEYBOARD ----------------

def shortcut_pressed():
    global last_shortcut_time

    current_time = time.monotonic()

    # Ignore accidental duplicate triggers
    if current_time - last_shortcut_time < 0.6:
        return

    last_shortcut_time = current_time

    events.put("toggle")


# ---------------- RECORDING ----------------

def start_recording():
    global stream, recording, audio_chunks

    audio_chunks = []

    print("\nStarting microphone...", flush=True)

    stream = sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        callback=audio_callback
    )

    stream.start()
    recording = True

    print("RECORDING STARTED", flush=True)


def stop_recording():
    global stream, recording

    print("\nStopping microphone...", flush=True)

    stream.stop()
    stream.close()
    stream = None
    recording = False

    if not audio_chunks:
        print("No audio captured.")
        return

    audio = np.concatenate(audio_chunks, axis=0)

    # Convert float audio to 16-bit WAV
    audio = np.clip(audio, -1, 1)
    audio = (audio * 32767).astype(np.int16)

    write(AUDIO_FILE, SAMPLE_RATE, audio)

    print("Audio saved successfully.", flush=True)
    print("Transcribing...", flush=True)

    try:
        text = transcribe_audio(AUDIO_FILE)

        print("\nTRANSCRIPTION:")
        print(text, flush=True)

        if text.strip():
            pyperclip.copy(text)
            time.sleep(0.3)
            pyautogui.hotkey("ctrl", "v")
            print("Text pasted successfully!", flush=True)

    except Exception as error:
        print("Transcription error:", error, flush=True)


# ---------------- MAIN PROGRAM ----------------

keyboard.on_release_key(
    "space",
    lambda event: shortcut_pressed()
)

print("\nVooFlow is ready!")
print("Press CTRL + ALT + SPACE to start/stop recording.")
print("Press CTRL + C in terminal to exit.\n", flush=True)

try:
    while True:

        try:
            event = events.get(timeout=0.2)
        except queue.Empty:
            continue

        print("Shortcut received!", flush=True)

        if not recording:
            try:
                start_recording()
            except Exception as error:
                print("Recording start error:", error, flush=True)
                stream = None
                recording = False

        else:
            try:
                stop_recording()
            except Exception as error:
                print("Recording stop error:", error, flush=True)
                recording = False
                stream = None

except KeyboardInterrupt:
    print("\nVooFlow stopped.")

finally:
    if stream is not None:
        stream.stop()
        stream.close()

    keyboard.unhook_all()
