# Transcribe

Small Python project to convert audio files (mp3/wav) to WAV and transcribe them using the SpeechRecognition library with Google Web Speech API. pydub + ffmpeg is used to handle format conversion.

Contents
- `transcribe.py` — CLI script. Usage:
  - Transcribe the default `sample_audio.mp3` (if present):
    python transcribe.py
  - Transcribe a file and save output:
    python transcribe.py path/to/file.mp3 --out result.txt
  - Change recognition language:
    python transcribe.py path/to/file.wav --lang en-GB

Setup
1. Install Python 3.11+.
2. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
3. Install ffmpeg and ensure it is on PATH (or in a standard location). On Windows you can download a static build and add the `bin` folder to System PATH.

Notes
- This repository intentionally excludes large binary sample audio files. Add your own audio file and pass its path as the first argument.
- The script uses the free Google Web Speech API (via SpeechRecognition). For production usage or higher reliability, consider using an authenticated speech API.

Tests & CI
- A minimal GitHub Actions workflow is included at `.github/workflows/ci.yml` that will run a syntax check and pytest on push/pull request.
- To run tests locally:
  ```powershell
  python -m pip install --upgrade pip
  python -m pip install -r requirements.txt pytest
  python -m pytest -q
  ```

License
MIT — see LICENSE file.
