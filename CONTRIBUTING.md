# Contributing

Thanks for stopping by! This is a small project, so contributing is simple:

1. **Report a bug** — open an issue with your OS, `ffmpeg -version`, the exact
   command you ran, and what happened vs. what you expected.
2. **Suggest a helper** — if you keep re-typing an ffmpeg command for
   short-form video, open an issue describing it. Small, single-purpose
   commands fit best.
3. **Send a pull request**
   - Keep each command a thin wrapper around one ffmpeg filter.
   - Pure logic (parsing, naming, filter strings) goes in `core.py` with a
     unit test in `tests/`.
   - Run the tests before pushing: `PYTHONPATH=src python -m pytest -q`
     (or `python -m unittest` style asserts are fine too).

No contribution is too small — a clearer README sentence counts.
