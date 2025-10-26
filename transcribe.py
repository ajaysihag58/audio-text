import os
import sys
import shutil
import argparse
from pydub import AudioSegment
import speech_recognition as sr


def find_ffmpeg():
    """Try to locate ffmpeg/ffprobe on PATH or in common locations."""
    # 1) check PATH
    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    if ffmpeg_path and ffprobe_path:
        return ffmpeg_path, ffprobe_path

    # 2) check common install locations
    common = [
        r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
        r"C:\ffmpeg\bin\ffmpeg.exe",
        os.path.expanduser(r"~\AppData\Local\Programs\ffmpeg\bin\ffmpeg.exe"),
        os.path.expanduser(
            r"~\AppData\Local\Programs\Gyan\ffmpeg\bin\ffmpeg.exe"),
    ]
    for f in common:
        if os.path.exists(f):
            # assume ffprobe is next to ffmpeg
            ffprobe = os.path.join(os.path.dirname(f), "ffprobe.exe")
            if os.path.exists(ffprobe):
                return f, ffprobe

    # 3) small recursive search under the user's home - limited scope to avoid long scans
    home = os.path.expanduser("~")
    for root, dirs, files in os.walk(home):
        if 'ffmpeg.exe' in files:
            ff = os.path.join(root, 'ffmpeg.exe')
            fp = os.path.join(root, 'ffprobe.exe')
            if os.path.exists(fp):
                return ff, fp
        # don't search too deep
        # stop searching inside node_modules, .git and AppData/Local/Temp
        if any(p in root.lower() for p in ('\\node_modules', '\\.git', '\\appdata\\local\\temp')):
            dirs[:] = []

    return None, None


def convert_audio_to_wav(audio_path):
    """Converts audio to wav using pydub (requires ffmpeg)."""
    if not audio_path.lower().endswith('.wav'):
        sound = AudioSegment.from_file(audio_path)
        wav_path = os.path.join(os.path.dirname(
            audio_path), "converted_audio.wav")
        sound.export(wav_path, format="wav")
        return wav_path
    return audio_path


def transcribe_audio(audio_path, lang='en-US'):
    """Transcribe an audio file and return the text.

    lang: BCP-47 style language code passed to Google's recognizer (default en-US).
    """
    if not os.path.exists(audio_path):
        print(f"Audio file not found: {audio_path}")
        return None

    recognizer = sr.Recognizer()
    wav_path = convert_audio_to_wav(audio_path)

    with sr.AudioFile(wav_path) as source:
        print("Listening...")
        audio_data = recognizer.record(source)
        print("Processing...")

        try:
            text = recognizer.recognize_google(audio_data, language=lang)
            print("\nTranscription:\n", text)
            return text
        except sr.UnknownValueError:
            print("Could not understand the audio.")
            return None
        except sr.RequestError as e:
            print("Speech recognition service is unavailable or raised an error:", e)
            return None


def main():
    parser = argparse.ArgumentParser(
        description='Transcribe audio files using SpeechRecognition + pydub (ffmpeg).')
    parser.add_argument('input', nargs='?', default='sample_audio.mp3',
                        help='Input audio file (default sample_audio.mp3)')
    parser.add_argument('--lang', default='en-US',
                        help='Language code for recognizer (default en-US)')
    parser.add_argument(
        '--out', help='Optional output file to write the transcription')
    args = parser.parse_args()

    # locate ffmpeg
    ffmpeg, ffprobe = find_ffmpeg()
    if ffmpeg:
        # point pydub to exact binaries
        AudioSegment.converter = ffmpeg
        AudioSegment.ffprobe = ffprobe
        print(f"Using ffmpeg: {ffmpeg}")
    else:
        print("Warning: ffmpeg/ffprobe not found. If you plan to convert mp3/other formats, install ffmpeg and ensure it's on PATH.")

    audio_file = args.input
    print(f"Audio file: {audio_file}")

    text = transcribe_audio(audio_file, lang=args.lang)
    if text and args.out:
        try:
            with open(args.out, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"Transcription written to {args.out}")
        except Exception as e:
            print(f"Failed to write output file: {e}")


if __name__ == '__main__':
    main()
