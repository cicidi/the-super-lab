"""youtube-research-pipeline: the finished page is one file with its pictures inside."""
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "personal-skills/youtube-research-pipeline/embed_images.py"


def run(folder, page):
    (folder / "raw").mkdir(exist_ok=True)
    (folder / "raw/p.html").write_text(page, encoding="utf-8")
    done = subprocess.run([sys.executable, str(SCRIPT), "raw/p.html", "prd/p.html"], cwd=folder, capture_output=True, text=True)
    out = folder / "prd/p.html"
    return done, out.read_text(encoding="utf-8") if out.exists() else None


@pytest.fixture
def topic(tmp_path):
    (tmp_path / "screenshots").mkdir()
    for name in ("video-a.png", "屋 顶.jpg", "b&c.png"):
        (tmp_path / "screenshots" / name).write_bytes(b"picture")
    return tmp_path


def test_every_way_to_name_a_picture_is_put_inside(topic):
    done, page = run(topic, """<style>body{background:url(../screenshots/video-a.png)} i{background:url("https://x.test/t.png")}</style>
<p>url(kept.png)</p><img alt="x" src="../screenshots/video-a.png"><IMG src='../screenshots/%E5%B1%8B%20%E9%A1%B6.jpg'>
<img src="../screenshots/b&amp;c.png" loading="lazy"><img src="data:image/png;base64,AA==">
<div style="background:url('../screenshots/video-a.png')"></div><script src="https://cdn.test/chart.js"></script>""")
    assert done.returncode == 0 and "5 picture(s) inside" in done.stdout, done.stderr
    assert "../screenshots" not in page and page.count("base64,cGljdHVyZQ==") == 5
    assert "url(kept.png)" in page and "https://cdn.test/chart.js" in page and "https://x.test/t.png" in page
    assert "url(data:image/png;base64,cGljdHVyZQ==)" in page


@pytest.mark.parametrize("src, said", [
    ("screenshots/video-a.png", "[missing or empty] screenshots/video-a.png"),
    ("https://x.test/a.png", "[on another website] https://x.test/a.png"),
    ("p.html", "[not a picture] p.html"),
])
def test_a_picture_that_cannot_be_put_inside_is_named_and_the_old_page_stays(topic, src, said):
    (topic / "prd").mkdir()
    (topic / "prd/p.html").write_text("old")
    done, page = run(topic, f'<img src="{src}"><img src="../screenshots/video-a.png">')
    assert done.returncode == 1 and said in done.stderr and page == "old"


def test_the_page_you_edit_is_never_overwritten(topic):
    (topic / "p.html").write_text("<img src='screenshots/video-a.png'>")
    done = subprocess.run([sys.executable, str(SCRIPT), "p.html", "./p.html"], cwd=topic, capture_output=True, text=True)
    assert done.returncode == 2 and (topic / "p.html").read_text() == "<img src='screenshots/video-a.png'>"
