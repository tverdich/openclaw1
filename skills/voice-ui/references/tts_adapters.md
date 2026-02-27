# TTS Adapters

## say (macOS built-in)

- Zero setup. Ships with macOS.
- List voices: `say -v '?'`
- Usage: `say -v Samantha -r 180 "Hello world"`
- Supports many languages natively.

## ElevenLabs (sag CLI)

- Requires API key and `sag` CLI installed.
- Premium, natural-sounding voices.
- Usage: `sag speak --voice "Rachel" "Hello world"`
- Cloud-based — audio is sent to ElevenLabs API.

## OpenClaw tts tool

- Built-in to OpenClaw. No extra install.
- Usage: call `tts(text="Hello world")` from agent context.
- Audio delivered to the current channel automatically.

## Adding a new adapter

1. Create a function that accepts (text, voice, rate) and produces audio output.
2. Register the engine name in voice-ui.json under ttsEngine.
3. Add a branch in voice_loop.py's speak() function.
