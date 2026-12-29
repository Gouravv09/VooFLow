# VooFlow 🎙️

**Your voice. Your words. Anywhere you type.**

VooFlow is a lightweight, local-first voice typing application for Windows. It converts speech into text using OpenAI Whisper running locally on your machine and automatically pastes the transcription into your active application.

The goal is simple: make voice typing faster, more convenient, and private without depending on cloud-based transcription services.

## ✨ Features

- **Global Keyboard Shortcut** – Start and stop recording from anywhere using `Ctrl + Alt + Space`.
- **Local Speech Recognition** – Uses OpenAI Whisper to transcribe audio locally.
- **Automatic Text Pasting** – Transcribed text is automatically copied and pasted into the currently focused application.
- **Floating Dynamic Island UI** – A compact interface that displays recording status.
- **Live Audio Visualization** – Animated waveform responds to microphone input.
- **Recording Status** – Visual indicators distinguish recording and idle states.
- **Privacy Focused** – Audio transcription runs locally rather than sending recordings to a cloud transcription API.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| OpenAI Whisper | Speech-to-text |
| PySide6 | Desktop application |
| HTML, CSS & JavaScript | Floating UI |
| GSAP | UI animations |
| SoundDevice | Microphone recording |
| NumPy & SciPy | Audio processing |
| Keyboard | Global keyboard shortcuts |
| Pyperclip & PyAutoGUI | Automatic text pasting |
| FFmpeg | Audio processing support |

## ⚙️ Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Gouravv09/VooFLow.git
cd VooFLow
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install openai-whisper sounddevice numpy scipy keyboard pyperclip pyautogui PySide6
```

Make sure FFmpeg is installed and available in your system PATH.

### 4. Run VooFlow

Open PowerShell as Administrator and execute:

```bash
python desktop_ui.py
```

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl + Alt + Space` | Start / Stop recording |
| `Ctrl + Alt + Q` | Exit VooFlow |

## 🔄 How It Works

1. Press the global keyboard shortcut.
2. VooFlow starts recording through your microphone.
3. Speak naturally.
4. Press the shortcut again to stop recording.
5. Whisper processes the recorded audio locally.
6. The transcribed text is automatically pasted into your active text field.

## 🔒 Privacy

VooFlow is designed around local processing. Its speech recognition uses a locally loaded Whisper model, so audio does not need to be uploaded to an external transcription API.

## 🚧 Project Status

VooFlow is currently under active development.

Planned improvements include:

- Improved transcription accuracy.
- Better multilingual speech recognition.
- More refined desktop animations.
- Windows executable packaging.
- Improved application stability and performance.
- Additional customization options.

## 🎯 Project Goal

The long-term goal is to build a smooth, minimal, and reliable voice typing experience for Windows — one that feels like a natural extension of the operating system.

---

**Built with Python, curiosity, and a lot of experimentation.**

⭐ If you find this project interesting, consider starring the repository.
