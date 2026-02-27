#!/usr/bin/env python3
"""
voice_loop.py — Hands-free voice loop for OpenClaw.

Usage:
  python3 voice_loop.py              # interactive loop
  python3 voice_loop.py --once       # single utterance
  python3 voice_loop.py --dictate    # transcription-only mode
  python3 voice_loop.py --text-only  # skip mic, type input instead

Dependencies: whisper, sox (rec), say (macOS)
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CONFIG_PATH = Path.home() / ".openclaw" / "voice-ui.json"

DEFAULTS = {
    "language": "en",
    "whisperModel": "turbo",
    "ttsEngine": "say",
    "ttsVoice": "Samantha",
    "ttsRate": 180,
    "silenceThreshold": 1.5,
    "recordDuration": 10,
    "dictationOutput": str(Path.home() / "Desktop" / "dictation.txt"),
}


def load_config():
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH) as f:
            cfg = json.load(f)
        for k, v in DEFAULTS.items():
            cfg.setdefault(k, v)
        return cfg
    return dict(DEFAULTS)


def save_config(cfg):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        json.dump(cfg, f, indent=2)


def check_mic():
    """Quick check: can SoX open the default audio input?"""
    try:
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        tmp.close()
        result = subprocess.run(
            ["rec", "-q", tmp.name, "rate", "16k", "channels", "1", "trim", "0", "0.1"],
            capture_output=True, timeout=5
        )
        os.unlink(tmp.name)
        return result.returncode == 0
    except Exception:
        return False


def record_audio(cfg):
    """Record from mic via SoX until silence or max duration."""
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    silence = str(cfg["silenceThreshold"])
    duration = str(cfg["recordDuration"])
    cmd = [
        "rec", "-q", tmp.name,
        "rate", "16k",
        "channels", "1",
        "trim", "0", duration,
        "silence", "1", "0.1", "1%", "1", silence, "1%",
    ]
    print("🎙️  Listening... (speak now, Ctrl-C to stop)")
    try:
        subprocess.run(cmd, check=True, timeout=int(float(duration)) + 10)
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Recording failed: {e}")
        os.unlink(tmp.name)
        return None
    except subprocess.TimeoutExpired:
        print("⚠️  Recording timed out.")
    except KeyboardInterrupt:
        pass
    return tmp.name


def text_fallback():
    """Fall back to typed input when mic is unavailable."""
    try:
        text = input("⌨️  Type your message (or 'q' to quit): ").strip()
        if text.lower() == "q":
            return None
        return text
    except (EOFError, KeyboardInterrupt):
        return None


def transcribe(audio_path, cfg):
    """Transcribe audio with Whisper CLI."""
    outdir = tempfile.mkdtemp()
    cmd = [
        "whisper", audio_path,
        "--model", cfg["whisperModel"],
        "--language", cfg["language"],
        "--output_format", "txt",
        "--output_dir", outdir,
    ]
    print("📝  Transcribing...")
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=120)
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Whisper failed: {e}")
        # Retry with smaller model
        print("🔄  Retrying with 'base' model...")
        cmd[cmd.index(cfg["whisperModel"])] = "base"
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=120)
        except Exception:
            print("❌  Transcription failed. Falling back to text input.")
            return None
    except subprocess.TimeoutExpired:
        print("⚠️  Transcription timed out.")
        return None
    txt_file = Path(outdir) / (Path(audio_path).stem + ".txt")
    if txt_file.exists():
        return txt_file.read_text().strip()
    return None


def speak(text, cfg):
    """Speak text aloud via configured TTS engine."""
    engine = cfg["ttsEngine"]
    # Strip [redacted] blocks
    import re
    text = re.sub(r'\[redacted\]', '', text)
    if not text.strip():
        return
    if engine == "say":
        try:
            cmd = ["say", "-v", cfg["ttsVoice"], "-r", str(cfg["ttsRate"]), text]
            subprocess.run(cmd, check=True, timeout=60)
        except Exception as e:
            print(f"⚠️  TTS failed ({e}). Showing text instead.")
            print(f"🔊  {text}")
    else:
        print(f"🔊  {text}")


def main():
    parser = argparse.ArgumentParser(description="OpenClaw Voice UI")
    parser.add_argument("--once", action="store_true", help="Single utterance mode")
    parser.add_argument("--dictate", action="store_true", help="Dictation mode (transcribe only)")
    parser.add_argument("--text-only", action="store_true", help="Skip mic, use typed input")
    parser.add_argument("--set", nargs="*", help="Set config key=value pairs")
    parser.add_argument("--test", action="store_true", help="Quick self-test and exit")
    args = parser.parse_args()

    cfg = load_config()

    # Handle --set
    if args.set:
        for pair in args.set:
            k, v = pair.split("=", 1)
            if k in cfg:
                if isinstance(DEFAULTS.get(k), (int, float)):
                    v = type(DEFAULTS[k])(v)
                cfg[k] = v
                print(f"  {k} = {v}")
        save_config(cfg)
        print("✅  Config saved.")
        return

    # Handle --test
    if args.test:
        print("🧪  Voice UI self-test")
        print(f"    Python:  {sys.version.split()[0]}")

        # Check whisper
        w = subprocess.run(["which", "whisper"], capture_output=True)
        print(f"    Whisper: {'✅ found' if w.returncode == 0 else '❌ not found'}")

        # Check rec (SoX)
        r = subprocess.run(["which", "rec"], capture_output=True)
        print(f"    SoX:     {'✅ found' if r.returncode == 0 else '❌ not found'}")

        # Check say
        s = subprocess.run(["which", "say"], capture_output=True)
        print(f"    say:     {'✅ found' if s.returncode == 0 else '❌ not found'}")

        # Check mic
        mic_ok = check_mic()
        print(f"    Mic:     {'✅ working' if mic_ok else '⚠️  unavailable (text fallback will be used)'}")

        # Quick TTS test
        print("    TTS test: ", end="", flush=True)
        try:
            subprocess.run(["say", "-v", cfg["ttsVoice"], "Voice UI test OK"], check=True, timeout=10)
            print("✅ spoke")
        except Exception:
            print("⚠️  TTS failed")

        print("🧪  Done.")
        return

    # Detect mic availability
    use_text = args.text_only
    if not use_text:
        mic_ok = check_mic()
        if not mic_ok:
            print("⚠️  Microphone not available (permission denied or no audio input device).")
            print("    Tip: Grant mic access in System Settings > Privacy & Security > Microphone")
            print("    Falling back to text input mode.\n")
            use_text = True

    print("🎧  OpenClaw Voice UI")
    print(f"    STT: whisper ({cfg['whisperModel']})  |  TTS: {cfg['ttsEngine']} ({cfg['ttsVoice']})")
    print(f"    Language: {cfg['language']}  |  Rate: {cfg['ttsRate']} wpm")
    print(f"    Input: {'⌨️  text' if use_text else '🎙️  microphone'}")
    print()

    while True:
        try:
            text = None

            if use_text:
                text = text_fallback()
                if text is None:
                    print("\n👋  Goodbye.")
                    break
            else:
                audio_path = record_audio(cfg)
                if audio_path is None:
                    print("    Switching to text input for this turn.")
                    text = text_fallback()
                    if text is None:
                        print("\n👋  Goodbye.")
                        break
                else:
                    text = transcribe(audio_path, cfg)
                    os.unlink(audio_path)
                    if not text:
                        print("⚠️  No speech detected. Try again.")
                        if args.once:
                            break
                        continue

            print(f"💬  You said: {text}")

            if args.dictate:
                out = Path(cfg["dictationOutput"]).expanduser()
                out.parent.mkdir(parents=True, exist_ok=True)
                with open(out, "a") as f:
                    f.write(f"{text}\n")
                print(f"📄  Appended to {out}")
            else:
                # In a full integration, this would call the OpenClaw API.
                # For now, echo back via TTS as a demo.
                reply = f"You said: {text}"
                print(f"🤖  {reply}")
                speak(reply, cfg)

            if args.once:
                break

        except KeyboardInterrupt:
            print("\n👋  Goodbye.")
            break


if __name__ == "__main__":
    main()
