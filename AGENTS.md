# Transcripts

Downloads YouTube audio, transcribes it with whisper.cpp and publishes the pages in `docs/`
with GitHub Pages, from `main`.

## Commands

- `uv sync`: install Python 3.11 and the locked dependencies into `.venv`
- `make check`: tests, ruff and ty, the same as CI
- `uvx prek run --all-files`: the pre-commit hooks
- `make html`: regenerate changed pages and every index. `uv run
  src/transcripts/generate_html.py --help` lists the narrower options.
- After changing a workflow: `gh actions-lock`, then `uvx zizmor .github/`

## Careful

- `data/transcripts/` and `docs/` hold about 30,000 generated files, 3 GB. Never search, read
  or format them all. Clone with `--filter=blob:none --sparse` if you only need the code.
- Don't edit `docs/` by hand. Change `src/transcripts/generate_html.py` and regenerate.
- `bash_transcribe_new_videos.sh` (`make transcribe_new`) downloads, commits and pushes to
  `main`. Don't run it to test something.
- `src/transcripts/transcribe_new_videos.py` does its work when imported.
- `generate_html.py` asks YouTube, with Firefox's cookies, for any video that isn't in
  `data/video_details_cache.json`.
- In a fresh clone, `data/modification_cache.json` (not committed) doesn't exist, so the first
  `make html` rewrites every page.
