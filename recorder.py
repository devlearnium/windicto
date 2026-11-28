import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import sounddevice as sd
import soundfile as sf
import numpy as np
import threading
import time
import os
import json
from collections import deque
from datetime import datetime

ctk.set_appearance_mode("Dark")


class FloatingVoiceWidget(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Настройка безрамочного прозрачного окна поверх всех окон
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.transparent_key = "#010101"
        self.configure(fg_color=self.transparent_key)
        self.attributes("-transparentcolor", self.transparent_key)

        # Размеры и начальная позиция в правом нижнем углу экрана
        self.size = 210
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        self.geometry(f"{self.size}x{self.size}+{screen_w - 280}+{screen_h - 280}")

        # Состояние записи
        self.is_recording = False
        self.audio_data = []
        self.samplerate = 44100
        self.start_time = 0
        self.is_hovered = False

        # Файл конфигурации в AppData, чтобы не засорять рабочий стол
        app_data = os.getenv("LOCALAPPDATA") or os.path.expanduser("~")
        self.config_dir = os.path.join(app_data, "VoiceWidget")
        os.makedirs(self.config_dir, exist_ok=True)
        self.config_file = os.path.join(self.config_dir, "config.json")

        # Загружаем сохранённые настройки
        config = self._load_config()
        self.mic_gain = config.get("mic_gain", 1.0)
        self.save_dir = config.get("save_dir", os.path.abspath("Записи"))
        saved_device_name = config.get("device_name", "По умолчанию")
        os.makedirs(self.save_dir, exist_ok=True)

        # Список микрофонов
        self.devices = self._get_input_devices()
        self.selected_device_idx = self.devices.get(saved_device_name, None)

        # Буфер для живой звуковой волны
        self.wave_bars = deque([0.05] * 22, maxlen=22)
        self.current_rms = 0.0

        # Переменные для перетаскивания виджета мышью
        self._drag_x = 0
        self._drag_y = 0
        self._moved = False

        # Всплывающее окно настроек
        self.settings_win = None

        self._setup_canvas()
        self._animate()

    def _load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _save_config(self):
        current_dev_name = "По умолчанию"
        for k, v in self.devices.items():
            if v == self.selected_device_idx:
                current_dev_name = k
                break

        data = {
            "save_dir": self.save_dir,
            "mic_gain": self.mic_gain,
            "device_name": current_dev_name
        }
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _get_input_devices(self):
        devices = {"По умолчанию": None}
        try:
            for idx, dev in enumerate(sd.query_devices()):
                if dev['max_input_channels'] > 0:
                    name = dev['name'][:32]
                    if name not in devices:
                        devices[name] = idx
        except Exception:
            pass
        return devices

    def _setup_canvas(self):
        self.canvas = tk.Canvas(
            self,
            width=self.size,
            height=self.size,
            bg=self.transparent_key,
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_mouse_up)
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Leave>", lambda e: setattr(self, "is_hovered", False))

    def _on_mouse_down(self, event):
        self._drag_x = event.x
        self._drag_y = event.y
        self._moved = False

    def _on_mouse_drag(self, event):
        dx = event.x - self._drag_x
        dy = event.y - self._drag_y
        if abs(dx) > 3 or abs(dy) > 3:
            self._moved = True
        x = self.winfo_x() + dx
        y = self.winfo_y() + dy
        self.geometry(f"+{x}+{y}")
        if self.settings_win and self.settings_win.winfo_exists():
            self._position_settings_window()

    def _on_mouse_up(self, event):
        if self._moved:
            return

        cx, cy = self.size // 2, self.size // 2
        dist_center = ((event.x - cx) ** 2 + (event.y - cy) ** 2) ** 0.5

        gx, gy = cx + 56, cy + 56
        dist_gear = ((event.x - gx) ** 2 + (event.y - gy) ** 2) ** 0.5

        if dist_gear <= 18:
            self.toggle_settings()
        elif dist_center <= 75:
            self.toggle_recording()

    def _on_mouse_move(self, event):
        cx, cy = self.size // 2, self.size // 2
        dist_center = ((event.x - cx) ** 2 + (event.y - cy) ** 2) ** 0.5
        gx, gy = cx + 56, cy + 56
        dist_gear = ((event.x - gx) ** 2 + (event.y - gy) ** 2) ** 0.5

        if dist_gear <= 18 or dist_center <= 48:
            self.canvas.config(cursor="hand2")
            self.is_hovered = dist_center <= 48
        else:
            self.canvas.config(cursor="fleur")
            self.is_hovered = False

    def _animate(self):
        self.canvas.delete("all")
        cx, cy = self.size // 2, self.size // 2

        outer_r = 82
        self.canvas.create_oval(
            cx - outer_r, cy - outer_r, cx + outer_r, cy + outer_r,
            fill="#16161A", outline="#2A2A32", width=2
        )

        if self.is_recording:
            level = min(self.current_rms * 14.0, 1.0)
            self.wave_bars.append(max(0.08, level))

            bar_count = len(self.wave_bars)
            total_w = 132
            step = total_w / bar_count
            start_x = cx - total_w / 2 + step / 2

            for i, val in enumerate(self.wave_bars):
                bx = start_x + i * step
                edge_factor = 1.0 - abs((i - bar_count / 2) / (bar_count / 2)) ** 1.8
                bar_h = 6 + (val * 46 * edge_factor)
                self.canvas.create_line(
                    bx, cy - bar_h / 2, bx, cy + bar_h / 2,
                    fill="#EF4444", width=3, capstyle="round"
                )

            elapsed = int(time.time() - self.start_time)
            mins, secs = divmod(elapsed, 60)
            self.canvas.create_text(
                cx, cy - 52,
                text=f"{mins:02d}:{secs:02d}",
                fill="#F87171",
                font=("Segoe UI", 11, "bold")
            )

            btn_r = 32
            btn_col = "#F87171" if self.is_hovered else "#DC2626"
            self.canvas.create_oval(
                cx - btn_r, cy - btn_r, cx + btn_r, cy + btn_r,
                fill=btn_col, outline="#16161A", width=3
            )
            sq = 10
            self.canvas.create_rectangle(
                cx - sq, cy - sq, cx + sq, cy + sq,
                fill="#FFFFFF", outline=""
            )
        else:
            idle_bars = (8, 14, 22, 16, 28, 36, 24, 32, 18, 26, 14, 8)
            step = 11
            start_x = cx - (len(idle_bars) - 1) * step / 2
            for i, h in enumerate(idle_bars):
                bx = start_x + i * step
                self.canvas.create_line(
                    bx, cy - h / 2, bx, cy + h / 2,
                    fill="#262936", width=3, capstyle="round"
                )

            btn_r = 36 if self.is_hovered else 34
            btn_col = "#3B82F6" if self.is_hovered else "#2563EB"
            self.canvas.create_oval(
                cx - btn_r, cy - btn_r, cx + btn_r, cy + btn_r,
                fill=btn_col, outline="#16161A", width=3
            )
            dot_r = 10
            self.canvas.create_oval(
                cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r,
                fill="#FFFFFF", outline=""
            )

        gx, gy = cx + 56, cy + 56
        gr = 16
        self.canvas.create_oval(
            gx - gr, gy - gr, gx + gr, gy + gr,
            fill="#232329", outline="#363640", width=1.5
        )
        self.canvas.create_text(
            gx, gy - 1,
            text="⚙",
            fill="#D1D5DB",
            font=("Segoe UI", 13)
        )

        self.after(25, self._animate)

    def toggle_settings(self):
        if self.settings_win and self.settings_win.winfo_exists():
            self.settings_win.destroy()
            self.settings_win = None
        else:
            self._open_settings()

    def _open_settings(self):
        self.settings_win = ctk.CTkToplevel(self)
        self.settings_win.overrideredirect(True)
        self.settings_win.attributes("-topmost", True)
        self.settings_win.configure(fg_color="#1C1C22")

        frame = ctk.CTkFrame(
            self.settings_win,
            fg_color="#1C1C22",
            border_width=1,
            border_color="#32323E",
            corner_radius=14
        )
        frame.pack(fill="both", expand=True)

        head = ctk.CTkFrame(frame, fg_color="transparent")
        head.pack(fill="x", padx=14, pady=(10, 4))

        ctk.CTkLabel(head, text="Настройки", font=("Segoe UI", 12, "bold"), text_color="#E5E7EB").pack(side="left")
        ctk.CTkButton(
            head, text="✕", width=22, height=22, corner_radius=11,
            fg_color="transparent", hover_color="#2D2D37", text_color="#9CA3AF",
            command=self.toggle_settings
        ).pack(side="right")

        ctk.CTkLabel(frame, text="Микрофон:", font=("Segoe UI", 11), text_color="#9CA3AF").pack(anchor="w", padx=14, pady=(4, 2))
        dev_names = list(self.devices.keys())
        current_name = next((k for k, v in self.devices.items() if v == self.selected_device_idx), "По умолчанию")

        self.mic_menu = ctk.CTkOptionMenu(
            frame,
            values=dev_names,
            width=210,
            height=28,
            font=("Segoe UI", 11),
            fg_color="#272730",
            button_color="#32323E",
            button_hover_color="#3F3F4E",
            command=self._on_device_change
        )
        self.mic_menu.set(current_name)
        self.mic_menu.pack(padx=14, pady=(0, 8))

        gain_row = ctk.CTkFrame(frame, fg_color="transparent")
        gain_row.pack(fill="x", padx=14)
        ctk.CTkLabel(gain_row, text="Чувствительность:", font=("Segoe UI", 11), text_color="#9CA3AF").pack(side="left")
        self.gain_val_label = ctk.CTkLabel(gain_row, text=f"{int(self.mic_gain * 100)}%", font=("Segoe UI", 11, "bold"), text_color="#60A5FA")
        self.gain_val_label.pack(side="right")

        self.gain_slider = ctk.CTkSlider(
            frame,
            from_=0.5,
            to=3.0,
            number_of_steps=25,
            width=210,
            button_color="#3B82F6",
            button_hover_color="#60A5FA",
            progress_color="#2563EB",
            command=self._on_gain_change
        )
        self.gain_slider.set(self.mic_gain)
        self.gain_slider.pack(padx=14, pady=(2, 8))

        folder_short = os.path.basename(self.save_dir) or self.save_dir
        self.change_dir_btn = ctk.CTkButton(
            frame,
            text=f"📂 Папка: {folder_short}",
            width=210,
            height=28,
            corner_radius=8,
            font=("Segoe UI", 11),
            fg_color="#272730",
            hover_color="#353542",
            text_color="#E5E7EB",
            command=self.change_save_folder
        )
        self.change_dir_btn.pack(padx=14, pady=(0, 8))

        btn_row = ctk.CTkFrame(frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=14, pady=(0, 12))
        ctk.CTkButton(
            btn_row, text="Открыть папку", width=105, height=28, corner_radius=8,
            font=("Segoe UI", 11), fg_color="#272730", hover_color="#353542",
            command=lambda: os.startfile(self.save_dir)
        ).pack(side="left")
        ctk.CTkButton(
            btn_row, text="Выход", width=95, height=28, corner_radius=8,
            font=("Segoe UI", 11), fg_color="#3B181A", hover_color="#592225", text_color="#FCA5A5",
            command=self.destroy
        ).pack(side="right")

        self.settings_win.update_idletasks()
        self._position_settings_window()

    def _position_settings_window(self):
        w, h = 238, 252
        x = self.winfo_x() - 14
        y = self.winfo_y() - h - 6
        if y < 10:
            y = self.winfo_y() + self.size + 6
        self.settings_win.geometry(f"{w}x{h}+{x}+{y}")

    def change_save_folder(self):
        new_dir = filedialog.askdirectory(title="Выберите папку для сохранения записей")
        if new_dir:
            self.save_dir = os.path.abspath(new_dir)
            os.makedirs(self.save_dir, exist_ok=True)
            self._save_config()
            if hasattr(self, "change_dir_btn") and self.change_dir_btn.winfo_exists():
                folder_name = os.path.basename(self.save_dir) or self.save_dir
                self.change_dir_btn.configure(text=f"📂 Папка: {folder_name}")

    def _on_device_change(self, choice):
        self.selected_device_idx = self.devices.get(choice, None)
        self._save_config()

    def _on_gain_change(self, value):
        self.mic_gain = round(float(value), 2)
        self.gain_val_label.configure(text=f"{int(self.mic_gain * 100)}%")
        self._save_config()

    def toggle_recording(self):
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        self.is_recording = True
        self.audio_data = []
        self.start_time = time.time()
        self.wave_bars = deque((0.05 for _ in range(22)), maxlen=22)
        threading.Thread(target=self.record_thread, daemon=True).start()

    def record_thread(self):
        def callback(indata, frames, time_info, status):
            if self.is_recording:
                amplified = np.clip(indata * self.mic_gain, -1.0, 1.0)
                self.audio_data.append(amplified.copy())
                self.current_rms = float(np.sqrt(np.mean(amplified ** 2)))

        try:
            with sd.InputStream(
                samplerate=self.samplerate,
                channels=1,
                device=self.selected_device_idx,
                callback=callback
            ):
                while self.is_recording:
                    sd.sleep(30)
        except Exception as e:
            self.is_recording = False
            self.after(0, lambda: messagebox.showerror("Ошибка микрофона", str(e)))

    def stop_recording(self):
        self.is_recording = False
        self.current_rms = 0.0

        if self.audio_data:
            recording = np.concatenate(self.audio_data, axis=0)
            filename = f"Запись_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.mp3"
            filepath = os.path.join(self.save_dir, filename)
            sf.write(filepath, recording, self.samplerate, format="MP3")


if __name__ == "__main__":
    app = FloatingVoiceWidget()
    app.mainloop()

