"""Core helpers. Pure functions are unit-tested; ffmpeg calls are thin wrappers."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path


def slugify(name: str) -> str:
    """Turn a title into a safe file stem: 'My Video! 01' -> 'my-video-01'."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "video"


def batch_names(files: list[str], prefix: str = "reel", start: int = 1) -> list[str]:
    """Plan sequential output names, keeping each file's extension."""
    names = []
    for i, f in enumerate(files, start=start):
        ext = Path(f).suffix.lower() or ".mp4"
        names.append(f"{slugify(prefix)}-{i:03d}{ext}")
    return names


def parse_srt(text: str) -> list[dict]:
    """Parse SRT text into [{'start': float, 'end': float, 'text': str}]."""
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        timing = next((ln for ln in lines if "-->" in ln), None)
        if not timing:
            continue
        start_s, end_s = [p.strip() for p in timing.split("-->")]

        def to_sec(ts: str) -> float:
            ts = ts.replace(",", ".")
            h, m, s = ts.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)

        body = " ".join(ln for ln in lines if "-->" not in ln and not ln.isdigit())
        if body:
            cues.append({"start": to_sec(start_s), "end": to_sec(end_s), "text": body})
    return cues


def karaoke_ass(cues: list[dict], font_size: int = 72, color: str = "FFE600") -> str:
    """Build an ASS subtitle file with one highlighted word at a time.

    Each cue is split into words shown sequentially across the cue duration,
    the classic one-word-at-a-time karaoke style used in short-form reels.
    """
    header = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, "
        "Outline, Alignment, MarginV\n"
        f"Style: Karaoke,Arial,{font_size},&H00{color[4:6]}{color[2:4]}{color[0:2]},"
        "&H00000000,-1,3,2,380\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Text\n"
    )

    def fmt(t: float) -> str:
        h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
        return f"{h}:{m:02d}:{s:05.2f}"

    lines = []
    for cue in cues:
        words = cue["text"].split()
        if not words:
            continue
        step = (cue["end"] - cue["start"]) / len(words)
        for i, word in enumerate(words):
            start = cue["start"] + i * step
            end = start + step
            lines.append(f"Dialogue: 0,{fmt(start)},{fmt(end)},Karaoke,{word}")
    return header + "\n".join(lines) + "\n"


def letterbox_filter(width: int = 1080, height: int = 1920) -> str:
    """ffmpeg filter: fit any video inside a vertical canvas, black bars."""
    return (
        f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,setsar=1"
    )


def run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args]
    subprocess.run(cmd, check=True)


def letterbox(src: str, dst: str, width: int = 1080, height: int = 1920) -> None:
    """Co a horizontal video into a 9:16 frame with black bars top/bottom."""
    run_ffmpeg(["-i", src, "-vf", letterbox_filter(width, height),
                "-c:a", "copy", dst])


def normalize_loudness(src: str, dst: str, target_lufs: float = -16.0) -> None:
    """Normalize loudness to a target LUFS (single-pass loudnorm)."""
    run_ffmpeg(["-i", src, "-af",
                f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
                "-c:v", "copy", dst])


def compress(src: str, dst: str, crf: int = 23, max_width: int = 1080) -> None:
    """Re-encode smaller: cap width, H.264 CRF, AAC audio."""
    run_ffmpeg(["-i", src, "-vf", f"scale='min({max_width},iw)':-2",
                "-c:v", "libx264", "-crf", str(crf), "-preset", "medium",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", dst])


def burn_subtitles(src: str, ass_path: str, dst: str) -> None:
    run_ffmpeg(["-i", src, "-vf", f"ass={ass_path}", "-c:a", "copy", dst])
