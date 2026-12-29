import sys
import os
import time
import threading
import keyboard
import sounddevice as sd
import numpy as np
import pyperclip
import pyautogui

from pathlib import Path
from scipy.io.wavfile import write
from transcriber import transcribe_audio

os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--enable-transparent-visuals"

from PySide6.QtCore import Qt, QUrl, Signal, QObject
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings


# ---------------- SETTINGS ----------------

SAMPLE_RATE = 44100
AUDIO_FILE = Path(__file__).parent / "recording_saved.wav"

HOTKEY = "ctrl+alt+space"
EXIT_HOTKEY = "ctrl+alt+q"


# ---------------- BRIDGE ----------------

class HotkeyBridge(QObject):
    toggle = Signal()
    volume = Signal(float)
    quit = Signal()


class DebugPage(QWebEnginePage):

    closeRequested = Signal()

    def javaScriptConsoleMessage(self, level, message, line, source):

        if message == "VOOFLOW_CLOSE_REQUEST":
            self.closeRequested.emit()
        else:
            print(f"JS | Line {line}: {message}")


# ---------------- MAIN WINDOW ----------------

class VooFlowWindow(QWebEngineView):

    def __init__(self):
        super().__init__()

        self.page_ready = False
        self.recording = False
        self.stream = None
        self.audio_chunks = []

        self.shutting_down = False

        self.bridge = HotkeyBridge()

        self.bridge.toggle.connect(self.toggle_recording)
        self.bridge.volume.connect(self.update_waveform)
        self.bridge.quit.connect(self.shutdown)

        # Full-screen transparent window
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground, True
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_NoSystemBackground, True
        )

        self.setAutoFillBackground(False)

        self.setStyleSheet(
            "background: transparent; border: none;"
        )

        screen = QApplication.primaryScreen().geometry()
        self.setGeometry(screen)

        # Island click area
        self.island_left = screen.x() + (screen.width() - 420) // 2
        self.island_top = screen.y()

        # Transparent browser page
        self.page_debug = DebugPage(self)
        self.setPage(self.page_debug)

        self.page().setBackgroundColor(
            QColor(0, 0, 0, 0)
        )

        settings = self.settings()

        settings.setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls,
            True
        )

        settings.setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls,
            True
        )

        self.page_debug.closeRequested.connect(
            self.handle_close_button
        )

        # Load HTML
        folder = Path(__file__).parent
        html_file = folder / "vooflow.html"

        print("HTML exists:", html_file.exists())
        print("GSAP exists:", (folder / "gsap.min.js").exists())

        self.loadFinished.connect(self.page_loaded)

        self.load(
            QUrl.fromLocalFile(str(html_file.resolve()))
        )

    # ---------------- CLICK THROUGH ----------------

    def nativeEvent(self, eventType, message):

        if sys.platform == "win32":

            import ctypes
            from ctypes import wintypes

            try:
                msg = ctypes.cast(
                    int(message),
                    ctypes.POINTER(wintypes.MSG)
                ).contents

                WM_NCHITTEST = 0x0084
                HTTRANSPARENT = -1

                if msg.message == WM_NCHITTEST:

                    x = ctypes.c_short(
                        msg.lParam & 0xFFFF
                    ).value

                    y = ctypes.c_short(
                        (msg.lParam >> 16) & 0xFFFF
                    ).value

                    inside_island = (
                        self.island_left <= x <= self.island_left + 420
                        and self.island_top <= y <= self.island_top + 80
                    )

                    if not inside_island:
                        return True, HTTRANSPARENT

            except Exception:
                pass

        return super().nativeEvent(eventType, message)

    # ---------------- HTML ----------------

    def page_loaded(self, success):

        print("HTML loaded:", success)

        if not success:
            print("ERROR: Could not load vooflow.html")
            return

        self.page().runJavaScript("""
            JSON.stringify({
                gsap: typeof gsap,
                open: typeof open,
                close: typeof close,
                setMicLevel: typeof setMicLevel
            })
        """, self.check_javascript)

    def check_javascript(self, result):

        print("JS STATUS:", result)

        self.page_ready = True

        print("VooFlow is ready.")

    def open_island(self):

        if self.page_ready:
            self.page().runJavaScript(
                "window.vooflowOpen ? window.vooflowOpen() : open();"
            )

    def close_island(self):

        if self.page_ready:
            self.page().runJavaScript(
                "window.vooflowClose ? window.vooflowClose() : close();"
            )

    def update_waveform(self, level):

        if self.page_ready and self.recording:

            self.page().runJavaScript(
                f"window.setMicLevel({level:.6f});"
            )

    # ---------------- RECORDING ----------------

    def audio_callback(self, indata, frames, time_info, status):

        if status:
            print("Audio warning:", status)

        self.audio_chunks.append(indata.copy())

        rms = float(np.sqrt(np.mean(indata ** 2)))

        self.bridge.volume.emit(rms)

    def toggle_recording(self):

        if self.shutting_down:
            return

        if not self.page_ready:
            print("Please wait. VooFlow is loading.")
            return

        if self.recording:
            self.stop_recording()

        else:
            self.start_recording()

    def start_recording(self):

        self.audio_chunks = []

        print("\nStarting microphone...", flush=True)

        try:

            self.stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype="float32",
                blocksize=1024,
                callback=self.audio_callback
            )

            self.stream.start()

            self.recording = True

            self.open_island()

            print("RECORDING STARTED", flush=True)

        except Exception as error:

            self.stream = None
            self.recording = False

            print("Recording start error:", error, flush=True)

    def stop_recording(self):

        print("\nStopping microphone...", flush=True)

        self.recording = False

        if self.stream is not None:

            try:
                self.stream.stop()
                self.stream.close()

            except Exception as error:
                print("Microphone stop error:", error)

            self.stream = None

        self.close_island()

        if not self.audio_chunks:

            print("No audio captured.")
            return

        audio = np.concatenate(
            self.audio_chunks,
            axis=0
        )

        audio = np.clip(audio, -1, 1)

        audio = (audio * 32767).astype(np.int16)

        write(
            str(AUDIO_FILE),
            SAMPLE_RATE,
            audio
        )

        print("Audio saved successfully.", flush=True)
        print("Transcribing...", flush=True)

        threading.Thread(
            target=self.transcribe_and_paste,
            daemon=True
        ).start()

    # ---------------- WHISPER ----------------

    def transcribe_and_paste(self):

        try:

            text = transcribe_audio(str(AUDIO_FILE))

            print("\nTRANSCRIPTION:")
            print(text, flush=True)

            if text.strip():

                pyperclip.copy(text)

                time.sleep(0.3)

                pyautogui.hotkey("ctrl", "v")

                print(
                    "Text pasted successfully!",
                    flush=True
                )

        except Exception as error:

            print(
                "Transcription error:",
                error,
                flush=True
            )

    # ---------------- CLOSE APPLICATION ----------------

    def handle_close_button(self):

        print("Close button clicked.")

        self.shutdown()

    def shutdown(self):

        if self.shutting_down:
            return

        self.shutting_down = True

        print("\nClosing VooFlow...", flush=True)

        # Stop recording without launching transcription
        self.recording = False

        if self.stream is not None:

            try:

                self.stream.stop()
                self.stream.close()

            except Exception as error:

                print(
                    "Microphone cleanup error:",
                    error,
                    flush=True
                )

            self.stream = None

        # Remove keyboard hooks
        keyboard.unhook_all()

        # Exit Qt application
        QApplication.quit()


# ---------------- START APPLICATION ----------------

app = QApplication(sys.argv)

window = VooFlowWindow()

window.show()

# Start/stop recording shortcut
keyboard.add_hotkey(
    hotkey=HOTKEY,
    callback=lambda: window.bridge.toggle.emit(),
    suppress=True
)

# Exit application shortcut
keyboard.add_hotkey(
    hotkey=EXIT_HOTKEY,
    callback=lambda: window.bridge.quit.emit(),
    suppress=True
)

print("--------------------------------")
print("VooFlow is running.")
print("CTRL + ALT + SPACE: Start / Stop")
print("CTRL + ALT + Q: Exit VooFlow")
print("--------------------------------")

try:

    sys.exit(app.exec())

finally:

    keyboard.unhook_all()

    if window.stream is not None:

        try:
            window.stream.stop()
            window.stream.close()

        except Exception:
            pass