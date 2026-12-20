# Faceless Video Tools

Small, honest `ffmpeg` helpers for people who make faceless short-form video
(Reels, Shorts, TikTok) and keep re-typing the same commands.

No cloud, no account, no watermark. If you have Python 3.10+ and `ffmpeg`,
you have everything.

## What it does

| Command | What you get |
|---|---|
| `fvt letterbox in.mp4 out.mp4` | Fit a horizontal video into a 9:16 (1080×1920) frame with black bars — nothing cropped, subtitles stay readable |
| `fvt loudness in.mp4 out.mp4 --lufs -16` | Normalize loudness so quiet background music / voiceover is actually audible |
| `fvt karaoke subs.srt subs.ass` | Turn an SRT into one-word-at-a-time karaoke ASS subtitles (big yellow text) |
| `fvt compress in.mp4 out.mp4 --crf 23` | Re-encode smaller for upload limits, faststart enabled |
| `fvt rename *.mp4 --prefix reel` | Preview sequential names (`reel-001.mp4`, …); add `--apply` to rename |

## Install

```bash
git clone https://github.com/whitelotus-web/faceless-video-tools.git
cd faceless-video-tools
pip install .
```

You also need `ffmpeg` on your PATH:

- macOS: `brew install ffmpeg`
- Ubuntu/Debian: `sudo apt install ffmpeg`
- Windows: `winget install Gyan.FFmpeg`

## Quick start

```bash
# Horizontal clip -> vertical reel, nothing cropped
fvt letterbox clip.mp4 reel.mp4

# Fix a too-quiet voiceover
fvt loudness reel.mp4 reel-loud.mp4 --lufs -16

# SRT -> karaoke subtitles, then burn them in with ffmpeg
fvt karaoke voice.srt voice.ass
ffmpeg -i reel-loud.mp4 -vf "ass=voice.ass" -c:a copy final.mp4

# Shrink before uploading
fvt compress final.mp4 final-small.mp4 --crf 23
```

See [`examples/`](examples/) for a sample SRT file you can try right away.

## Why

These are the exact steps that come up again and again when producing
faceless reels in batches: letterboxing landscape sources, rescuing quiet
audio, karaoke captions, and keeping file names sane. Each command is a
thin, readable wrapper around one ffmpeg filter, so you can read the source
and adapt it.

## Roadmap

- [ ] Batch mode: run a command over a whole folder
- [ ] Two-pass loudnorm for tighter LUFS targets
- [ ] Karaoke word timing from word-level timestamps (Whisper JSON)
- [ ] Safe-area guide overlay for Reels/Shorts UI

Ideas and bug reports are welcome in
[Issues](https://github.com/whitelotus-web/faceless-video-tools/issues) —
see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
