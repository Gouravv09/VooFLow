# VooFlow

### Local AI-powered voice typing for Windows

VooFlow is a desktop voice-typing application designed to turn speech into text directly on your computer. It combines a global keyboard shortcut, microphone capture, local speech recognition with OpenAI Whisper, and a compact floating interface.

The goal is simple: start speaking from any application, stop recording with the same shortcut, and have the transcription inserted into the currently focused text field.

---

## Preview

### VooFlow desktop interface

![VooFlow desktop interface](assets/vooflow-desktop.webp)

### Floating Dynamic Island interface

![VooFlow floating interface](assets/vooflow-island.webp)

---

## Features

- **Global keyboard shortcut** — activate voice recording without opening the application window.
- **Local speech recognition** — uses OpenAI Whisper to transcribe audio on the computer.
- **Floating interface** — a compact, top-centre Dynamic Island-inspired interface.
- **Live audio visualisation** — waveform animation responds to microphone input.
- **Recording indicator and timer** — shows the current recording state and elapsed time.
- **Clipboard integration** — transcription is copied and pasted into the active application.
- **Background operation** — designed to remain available while working in other applications.
- **Windows desktop support** — built with Python and PySide6.

## How it works

1. Launch VooFlow.
2. Press `Ctrl + Alt + Space` to start recording.
3. Speak naturally into your microphone.
4. Press `Ctrl + Alt + Space` again to stop recording.
5. VooFlow processes the audio using the local Whisper model.
6. The resulting text is copied and pasted into the active text field.

Use `Ctrl + Alt + Q` to exit the application.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python | Core application logic |
| OpenAI Whisper | Local speech-to-text transcription |
| PySide6 | Desktop window and application framework |
| HTML, CSS and JavaScript | Floating interface |
| GSAP | Interface animations |
| SoundDevice | Microphone audio capture |
| NumPy and SciPy | Audio processing and WAV file handling |
| PyAutoGUI | Keyboard automation and text pasting |
| Pyperclip | Clipboard integration |
| PyInstaller | Windows executable packaging |

## Installation and development

### Requirements

- Windows 10 or Windows 11
- Python
- A working microphone
- FFmpeg installed and available on `PATH`

### 1. Clone the repository

```bash
git clone https://github.com/gouravv09/VooFLow.git
cd VooFLow
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
venv\\Scripts\\activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run VooFlow

Run the desktop application:

```bash
python desktop_ui.py
```

The global keyboard hook may require running the terminal with administrator privileges on Windows.

## Build the Windows executable

The project uses PyInstaller for packaging. A one-folder build can be created with:

```bash
python -m PyInstaller --noconfirm --clean --windowed --onedir --name VooFlow --add-data "vooflow.html:." --add-data "gsap.min.js:." desktop_ui.py
```

The packaged application will be created inside the `dist` directory.

## Project structure

```text
VooFlow/
├── assets/
│   ├── vooflow-desktop.webp
│   └── vooflow-island.webp
├── desktop_ui.py
├── transcriber.py
├── vooflow.html
├── gsap.min.js
├── requirements.txt
├── VooFlow.spec
└── README.md
```

## Privacy

VooFlow is designed around local audio processing. Audio is sent to the local Whisper model for transcription rather than relying on a hosted speech-to-text API. Microphone access is used when recording is active.

## Development status

VooFlow is under active development. The desktop interface, global shortcut handling, microphone capture, and local transcription pipeline are being developed and tested. Packaging and background-use behaviour are also being refined.

## Future improvements

- Reliable automatic launch when Windows starts.
- More robust focus handling when pasting transcriptions into other applications.
- Improved application lifecycle and exit behaviour.
- Further performance and packaging optimisation.
- Additional language transcription improvements.

---

**VooFlow — Speak. Transcribe. Flow.**
