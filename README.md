# 🎙️ Minimalist Floating Voice Recorder for Windows

A sleek, borderless floating voice recorder widget for Windows that stays always-on-top. Record audio with a single click and automatically save it in a compact, high-quality **MP3** format.

## ✨ Features
* **One-Click Recording:** Click the circle to start recording, click again to stop and save instantly.
* **Real-Time Audio Visualizer:** Live voice waveform bars react smoothly to your speech while recording.
* **Borderless Floating Widget:** Drag and place it anywhere on your screen; stays always-on-top over other windows.
* **Compact MP3 Format:** Recordings take 5–7x less storage space than raw WAV while preserving crisp audio quality and universal compatibility.
* **Quick Settings Menu (`⚙`):** Select your input microphone, adjust microphone gain/sensitivity (50%–300%), and choose a custom output folder (settings are saved automatically).

---

## 📥 Download & Run (For Users)

1. Go to the **[Releases](../../releases)** page on the right and download **`Диктофон.exe`** (or `VoiceRecorder.exe`).
2. Double-click the downloaded file to launch it—no installation required.

> **Note:** On first launch, Windows SmartScreen may show a warning because the executable is not signed with a paid developer certificate. Click **"More info"** → **"Run anyway"** to proceed.

---

## 🛠️ Run from Source & Build `.exe` (For Developers)

1. Clone the repository and navigate to the project folder:
   ```bash
   git clone https://github.com
   cd YOUR_REPOSITORY
   ```

2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python recorder.py
   ```

4. Build a standalone `.exe` file:
   ```bash
   python -m PyInstaller --noconfirm --onefile --windowed --collect-all customtkinter --name="VoiceRecorder" recorder.py
   ```
   The compiled executable will be generated inside the `dist/` folder.
