"""Jekyll(Chirpy) _posts → Hugo(Blowfish) content/posts 일회성 변환 스크립트.

실행: uv run --with pyyaml python tools/migrate_from_jekyll.py <live_urls.txt>
  live_urls.txt = 이전 사이트 sitemap.xml 의 <loc> 목록 (한 줄에 하나)

하는 일
- front matter: date/title/categories/tags 유지, image → featureimage, layout 제거
- 대표 이미지(외부 URL)를 static/img/posts/ 로 내려받아 로컬 경로로 바꾼다.
  (GitHub 첨부 URL 은 언젠가 바뀔 수 있고, 빌드 때마다 원격에서 받으면 느리다)
- 기존 주소를 `url:` 로 박는다. Jekyll 은 파일명 슬러그에서 공백을 '-' 로 바꾸는 등
  규칙이 Hugo 와 달라서, 추측하지 않고 실제 sitemap 주소를 그대로 쓴다.
  utterances 댓글이 pathname 으로 이슈를 찾기 때문에 주소가 1글자라도 바뀌면 댓글이 끊긴다.
"""

import mimetypes
import pathlib
import sys
import unicodedata
import urllib.parse
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_posts"
DST = ROOT / "content" / "posts"
IMG = ROOT / "static" / "img" / "posts"
NFC = lambda s: unicodedata.normalize("NFC", s)  # macOS 파일명은 NFD 로 올 수 있다


def live_slugs(path):
    out = {}
    for line in open(path):
        u = NFC(urllib.parse.unquote(line.strip()))
        if "/posts/" in u:
            slug = u.split("/posts/")[1].rstrip("/")
            out[slug] = "/posts/" + slug + "/"
    return out


def fetch(url, stem):
    if url.startswith("https://lcw3176.github.io/"):  # 옛 사이트 자기 자신의 파일은 로컬에서 복사
        local = ROOT / urllib.parse.unquote(url.split("lcw3176.github.io/", 1)[1])
        ext = local.suffix
        data = local.read_bytes()
    else:
        # 위키미디어는 정해진 썸네일 크기만 허용한다 (1200px → 400). 1280px 로 바꿔 받는다.
        url = url.replace("/1200px-", "/1280px-")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
            ctype = r.headers.get_content_type()
        ext = mimetypes.guess_extension(ctype) or pathlib.Path(urllib.parse.urlparse(url).path).suffix
        if ext in (".jpe", ".jpeg"):
            ext = ".jpg"
    if not data or len(data) < 200:
        raise RuntimeError(f"빈 이미지: {url}")
    out = IMG / f"{stem}{ext}"
    out.write_bytes(data)
    return f"/img/posts/{out.name}"


def main():
    live = live_slugs(sys.argv[1])
    DST.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    seen = set()
    for i, f in enumerate(sorted(SRC.glob("*.md"))):
        text = NFC(f.read_text())
        _, fm_raw, body = text.split("---", 2)
        fm = yaml.safe_load(fm_raw)
        name = NFC(f.stem)
        jslug = name[11:]
        url = live.get(jslug) or live.get(jslug.replace(" ", "-"))
        if not url:
            raise SystemExit(f"라이브 주소를 못 찾음: {name}")
        seen.add(url)

        new = {"title": fm["title"], "date": str(fm["date"]), "url": url}
        cats = fm.get("categories") or []
        if cats:
            new["categories"] = cats
        if fm.get("tags"):
            new["tags"] = fm["tags"]
        if fm.get("image"):
            new["featureimage"] = fetch(fm["image"].strip(), f"{name[:10]}-{i:03d}")

        head = yaml.safe_dump(new, allow_unicode=True, sort_keys=False, width=1000)
        (DST / f"{name}.md").write_text(f"---\n{head}---\n{body.lstrip(chr(10))}")
        print("ok", name)
    missing = set(live.values()) - seen
    if missing:
        raise SystemExit(f"옮겨지지 않은 라이브 글: {missing}")


if __name__ == "__main__":
    main()
