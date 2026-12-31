"""Run the real command on a small copy of the project, with no network."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
LINE = "[00:00:00.000 --> 00:00:02.000]   Hello there.\n"
# id: (upload date, title, duration in seconds). Every id is cached, so nothing is fetched.
VIDEOS = {
    "aaaaaaaaaaa": ("20240101", "Oldest", 600),
    "bbbbbbbbbbb": ("20250301", "Newest", 125),
    "ccccccccccc": ("20240601", "Same day, first", 60),
    "ddddddddddd": ("20240601", "Same day, second", None),
    "eeeeeeeeeee": (None, "No date", 3600),
}


@pytest.fixture
def project(tmp_path):
    shutil.copytree(SRC, tmp_path / "src")
    for folder in ("configs", "data/transcripts", "docs"):
        (tmp_path / folder).mkdir(parents=True)
    channels = [{"name": "my_channel", "file": "ids.txt"}]
    (tmp_path / "configs/channels.json").write_text(json.dumps(channels))
    # The first id is listed twice, as some are in the real data.
    ids = [*VIDEOS, "aaaaaaaaaaa"]
    (tmp_path / "data/ids.txt").write_text("\n".join(ids) + "\n")
    cache = {
        video_id: {
            "id": video_id,
            "title": title,
            "upload_date": date,
            "duration": duration,
            "webpage_url": f"https://www.youtube.com/watch?v={video_id}",
            "thumbnail": "thumb.jpg",
            "chapters": [],
        }
        for video_id, (date, title, duration) in VIDEOS.items()
    }
    cache_file = tmp_path / "data/video_details_cache.json"
    cache_file.write_text(json.dumps(cache))
    for video_id in VIDEOS:
        (tmp_path / f"data/transcripts/{video_id}.txt").write_text(LINE)
    return tmp_path


def generate(project, *args):
    # PYTHONPATH makes the copy win over the installed package, so the real docs/ is untouched.
    done = subprocess.run(
        [sys.executable, "src/transcripts/generate_html.py", *args],
        cwd=project,
        env={**os.environ, "PYTHONPATH": str(project / "src")},
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stderr
    assert "ERROR" not in done.stderr
    return done.stderr


def rows(page):
    return page.read_text().split("<tr")[2:]


def test_writes_every_page(project):
    generate(project)
    docs = project / "docs"
    assert (docs / "index.html").exists()
    for video_id in VIDEOS:
        assert "Hello there." in (docs / f"{video_id}.html").read_text()
        transcript = docs / f"transcript_{video_id}.html"
        assert "<p>Hello there.</p>" in transcript.read_text()


def test_all_channels_index_is_newest_first_and_striped(project):
    generate(project)
    found = rows(project / "docs/index_all_channels.html")
    titles = [row.split("<td>")[2].removesuffix("</td>") for row in found]
    assert titles == [
        "Newest",
        "Same day, first",
        "Same day, second",
        "Oldest",
        "Oldest",
        "No date",
    ]
    # A repeated video keeps the stripe of its first row.
    striped = ["background-color" in row.split(">")[0] for row in found]
    assert striped == [True, False, True, False, False, False]


def test_second_run_keeps_unchanged_pages(project):
    generate(project)
    page = project / "docs/aaaaaaaaaaa.html"
    page.write_text("untouched")
    assert "aaaaaaaaaaa are up to date" in generate(project)
    assert page.read_text() == "untouched"


def test_yt_dlp_loads():
    # generate_html.py imports yt-dlp only when it needs the network, so this
    # is what notices an upgrade that doesn't install.
    from yt_dlp import YoutubeDL

    with YoutubeDL({"quiet": True}) as ydl:
        assert ydl.params["quiet"]
