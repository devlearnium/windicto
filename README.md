# 🎙️ WinDicto — Minimalist Floating Voice Recorder for Windows

A sleek, borderless floating voice recorder widget for Windows that stays always-on-top, featuring one-click recording, a live audio visualizer, MP3 compression, and a quick settings menu.

## ✨ Features
* **One-Click Recording:** Start and stop/save with a single click.
* **Real-Time Visualizer:** Live waveform bars reacting to speech.
* **Floating Widget:** Borderless, drag-and-drop, always-on-top.
* **Compact MP3:** Space-saving format with crisp quality.
* **Quick Settings (`⚙`):** Choose microphone, adjust gain (50%–300%), and set output folders.

## 📥 Download & Run
1. Visit the **[Releases](https://github.com)** page and download `WinDicto.exe`.
2. Run the executable directly (bypass Windows SmartScreen via *More info -> Run anyway* if unsigned).

## 🛠️ Developer Setup & Build
1. Clone the repo and install dependencies:
   ```bash
   git clone https://github.com
   cd windicto
   pip install -r requirements.txt
   ```
2. Run or build the app:
   ```bash
   python recorder.py
   python -m PyInstaller --noconfirm --onefile --windowed --collect-all customtkinter --name="WinDicto" recorder.py
   ```

## 📄 License
Licensed under the **GPL-3.0 License** (see [LICENSE](LICENSE)).
