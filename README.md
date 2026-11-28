# 🎙️ WinDicto — Минималистичный плавающий диктофон для Windows

Легкий виджет записи голоса поверх всех окон с функцией записи в один клик, визуализатором звука и сжатием в MP3.

## ✨ Возможности
* **Запись в один клик:** Быстрый старт и сохранение.
* **Живой визуализатор:** Анимация волны в реальном времени.
* **Плавающее окно:** Всегда поверх остальных окон.
* **Компактный MP3:** Экономия места при хорошем качестве.
* **Настройки (`⚙`):** Выбор микрофона, усиление (50%–300%) и папка сохранения.

## 📥 Запуск и скачивание
1. Скачайте файл `WinDicto_rus_.exe` со страницы **[Releases](https://github.com)** или по прямой ссылке:
   * 🇷🇺 **[Download WinDicto_rus_.exe](https://github.com/download/v1.0.0/WinDicto_rus_.exe)**
2. Запустите файл двойным кликом.

## 🛠️ Сборка для разработчиков
```bash
git clone https://github.com
cd windicto
pip install -r requirements.txt
python -m PyInstaller --noconfirm --onefile --windowed --collect-all customtkinter --name="WinDicto_rus_" recorder.py
```

## 📄 Лицензия
Распространяется под лицензией **GPL-3.0** (см. [LICENSE](LICENSE)).
