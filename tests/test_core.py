from faceless_video_tools.core import (
    batch_names, karaoke_ass, letterbox_filter, parse_srt, slugify,
)

SRT = """1
00:00:00,000 --> 00:00:02,000
Hello brave new world

2
00:00:02,000 --> 00:00:03,500
Second line here
"""


def test_slugify():
    assert slugify("My Video! 01") == "my-video-01"
    assert slugify("!!!") == "video"


def test_batch_names():
    assert batch_names(["a.MP4", "b.mov"], prefix="Reel") == [
        "reel-001.mp4", "reel-002.mov"]


def test_parse_srt():
    cues = parse_srt(SRT)
    assert len(cues) == 2
    assert cues[0] == {"start": 0.0, "end": 2.0, "text": "Hello brave new world"}
    assert cues[1]["end"] == 3.5


def test_karaoke_one_word_at_a_time():
    ass = karaoke_ass(parse_srt(SRT))
    dialogues = [ln for ln in ass.splitlines() if ln.startswith("Dialogue:")]
    # 4 words + 3 words = 7 one-word events
    assert len(dialogues) == 7
    assert dialogues[0].endswith(",Hello")
    assert "PlayResX: 1080" in ass


def test_letterbox_filter():
    f = letterbox_filter()
    assert "scale=1080:1920" in f and "pad=1080:1920" in f and "black" in f
