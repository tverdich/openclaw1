---
name: voice-ui
description: Voice-driven interaction loop for OpenClaw — speech-to-text (STT) input via Whisper, text-to-speech (TTS) output, and optional wake-word activation. Use when the user wants hands-free interaction, spoken summaries, voice-controlled tasks, dictation to notes, or accessibility-friendly narration. Also use when asked about voice settings (language, speed, voice selection).
---

# Voice UI

Hands-free voice loop: listen → transcribe → prompt OpenClaw → speak the reply.

## Quick start

1. Ensure dependencies are installed (see Dependencies below).
2. Run the voice loop:
   `python3 scripts/voice_loop.py`

3. Speak after the prompt tone. The system transcribes via Whisper, sends text to OpenClaw, and reads the response aloud.

## Dependencies

- **Whisper CLI** (brew install openai-whisper)
- **Python 3.10+**
- **SoX** (brew install sox) for mic recording.
- **say** (macOS built-in) for TTS.

## Workflows

### Interactive voice loop

Mic → SoX record → Whisper STT → OpenClaw → TTS → speaker

### Dictation mode

`python3 scripts/voice_loop.py --dictate`
Appends transcription to `~/Desktop/dictation.txt`. Useful for note-taking.

## Safety and privacy

- **On-device by default.** Whisper and `say` run locally.
- Sensitive prompts (passwords, secrets) are stripped from TTS output.
