# Wake Word Support

## Overview

Wake word detection allows the voice loop to stay idle until a trigger phrase is spoken (e.g., "Hey OpenClaw").

## Options

- **Porcupine** (Picovoice) — lightweight, on-device, supports custom wake words. Free tier available.
  - Install: `pip install pvporcupine`
- **openWakeWord** — open-source, runs locally.
  - Install: `pip install openwakeword`

## Privacy

- Both options run entirely on-device. No audio is sent externally.
- Wake word detection only activates the recording pipeline; it does not transcribe ambient audio.

## Integration

Set `wakeWord` in `~/.openclaw/voice-ui.json` to your chosen trigger phrase.
The voice_loop.py script will idle until the wake word is detected before recording.
