# VoiceBible - Offline Voice-Activated Scripture Display System

## Project Overview

VoiceBible is a Windows desktop application designed for church leaders, pastors, and speakers. It allows users to speak a Bible reference aloud (e.g., "John 3 16") and have the corresponding verse instantly displayed on a main control panel and a separate, full-screen projection window. The application is designed to work completely offline, making it reliable for use in environments with limited or no internet access.

## Features

- **Voice-Activated Verse Lookup**: Uses `faster-whisper` for fast and accurate speech-to-text.
- **Offline Bible Database**: All 66 books of the KJV Bible are stored locally in JSON format.
- **Dual-Screen Display**: A main control panel for the speaker and a high-contrast, large-font projection window for the audience.
- **Manual Search**: A text-based search option as a reliable backup.
- **Verse Navigation**: Easily navigate to the previous or next verse.
- **History**: A clickable history of the last 10 verses.
- **Keyboard Shortcuts**: F11 to toggle projection mode.

## Project Structure

```
VoiceBible/
├── bible_voice_app.py      # Main application source code
├── bible_books/            # Directory containing all 66 Bible JSON files
│   ├── Genesis.json
│   ├── ...
│   └── Books.json
├── assets/                 # (Optional) For icons or other assets
└── requirements.txt        # Python dependencies
```

## Setup and Installation (for Development)

### Prerequisites

- Python 3.10+
- `pip` and `venv` (recommended)
- For Debian/Ubuntu-based systems, FFmpeg is required for the `av` library:
  ```bash
  sudo apt-get update
  sudo apt-get install -y ffmpeg libavformat-dev libavdevice-dev libavfilter-dev libswscale-dev
  ```

### Installation Steps

1.  **Clone the Bible Data**:
    The Bible JSON files are not included in this repository. You must clone them from the original source:
    ```bash
    git clone https://github.com/aruljohn/Bible-kjv.git bible_books
    ```

2.  **Create a Virtual Environment** (Recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

### Running the Application

Once the setup is complete, you can run the application with the following command:
```bash
python bible_voice_app.py
```

The application will start, and the main control panel will appear. The first time you run it, the `faster-whisper` model will be downloaded, which may take a few moments. Subsequent launches will be faster.

## How to Use

1.  **Wait for "Ready" Status**: The application will initially show "Loading speech model...". Once it changes to "Status: Ready", you can proceed.
2.  **Voice Search**:
    - Click the **Listen 🎤** button. The status will change to "Listening...", and the button will turn red.
    - Speak a Bible reference clearly (e.g., "Genesis chapter 1 verse 1").
    - The application will record for up to 5 seconds. You can also click **Stop** to end the recording early.
    - The status will change to "Processing...", and the detected text will be shown.
    - If the reference is valid, the verse will be displayed.
3.  **Manual Search**:
    - Type a reference (e.g., "John 3:16") into the "Manual Search" box.
    - Click **Go**.
4.  **Projection Mode**:
    - Click the **Project Mode** button or press **F11** to open a full-screen window.
    - If a second monitor is detected, the window will appear there. Otherwise, it will open on the primary monitor.
    - Press **F11** or **Esc**, or close the window, to exit projection mode.
5.  **Navigation**:
    - Use the **← Previous** and **Next →** buttons to navigate to adjacent verses.
6.  **History**:
    - The last 10 unique verses are shown at the bottom. Click on any of them to instantly display that verse again.
