"""Command line interface: fvt <command> ..."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import core


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="fvt",
        description="Small ffmpeg helpers for faceless short-form video creators.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("letterbox", help="Fit a video into a 9:16 frame, black bars")
    p.add_argument("input"); p.add_argument("output")
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1920)

    p = sub.add_parser("loudness", help="Normalize loudness to target LUFS")
    p.add_argument("input"); p.add_argument("output")
    p.add_argument("--lufs", type=float, default=-16.0)

    p = sub.add_parser("compress", help="Re-encode smaller (H.264 CRF)")
    p.add_argument("input"); p.add_argument("output")
    p.add_argument("--crf", type=int, default=23)
    p.add_argument("--max-width", type=int, default=1080)

    p = sub.add_parser("karaoke", help="Convert an SRT file to one-word karaoke ASS")
    p.add_argument("input", help="Input .srt file")
    p.add_argument("output", help="Output .ass file")
    p.add_argument("--font-size", type=int, default=72)

    p = sub.add_parser("rename", help="Batch-rename videos sequentially (dry-run default)")
    p.add_argument("files", nargs="+")
    p.add_argument("--prefix", default="reel")
    p.add_argument("--apply", action="store_true", help="Actually rename files")

    args = parser.parse_args(argv)

    if args.command == "letterbox":
        core.letterbox(args.input, args.output, args.width, args.height)
    elif args.command == "loudness":
        core.normalize_loudness(args.input, args.output, args.lufs)
    elif args.command == "compress":
        core.compress(args.input, args.output, args.crf, args.max_width)
    elif args.command == "karaoke":
        cues = core.parse_srt(Path(args.input).read_text(encoding="utf-8"))
        Path(args.output).write_text(
            core.karaoke_ass(cues, font_size=args.font_size), encoding="utf-8")
        print(f"Wrote {args.output} from {len(cues)} cues")
    elif args.command == "rename":
        names = core.batch_names(args.files, prefix=args.prefix)
        for src, dst in zip(args.files, names):
            target = Path(src).with_name(dst)
            print(f"{src} -> {target}")
            if args.apply:
                Path(src).rename(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
