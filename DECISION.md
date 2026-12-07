# 결정 기록

## 2026-12 Jekyll(Chirpy) → Hugo(Blowfish) 이전

**왜**: Chirpy 디자인에 질렸고, blowfish.page 의 Blog 탭(어두운 그라데이션 배경 + 떠 있는 헤더 +
썸네일 카드 그리드) 모양을 원했다. Blowfish 는 그 화면을 만든 테마 그 자체라 설정만 맞추면 된다.
비슷한 Astro 테마(Devosfera, Astro Haze 등)는 아직 작고 신생이라 또 갈아탈 위험이 있었다.

**글쓰기**: Pages CMS (app.pagescms.org) 로 웹에서 쓴다. 설정은 `.pages.yml`.

### 구조

- 글: `content/posts/*.md` / 이미지: `static/img/posts/` / 테마: `themes/blowfish` (git submodule, v3.12.0 고정)
- 설정: `config/_default/` (hugo·params·languages.ko·menus.ko·markup)
- 댓글: `layouts/partials/comments.html` (utterances, pathname 매핑)
- 배포: `.github/workflows/hugo.yml` → GitHub Pages (main 푸시 시)
- 일회성 변환 스크립트: `tools/migrate_from_jekyll.py` (다시 돌릴 일 없음, 기록용)

### 발견한 함정

1. **옛 주소는 추측하지 말고 sitemap 에서 가져온다.** Jekyll 은 파일명 슬러그의 공백을 `-` 로
   바꾸는 등 규칙이 다르다("그래도, 내일은 아닐거야" → `그래도,-내일은-아닐거야`). 옮긴 93개 글은
   front matter `url:` 로 실제 옛 주소를 고정했다. utterances 가 pathname 으로 이슈를 찾기 때문에
   주소가 바뀌면 댓글이 끊긴다. 옛 `/page2/`~`/page10/` 은 `/posts/` 로 리다이렉트.
2. **Blowfish 대표 이미지는 "리소스"로만 찾는다.** `static/` 의 파일은 리소스가 아니라서 썸네일이
   에러 없이 빠진다. `static/img` 를 `assets/img` 로도 마운트했다 (`hugo.toml` 의 module.mounts).
3. **대표 이미지를 외부 URL 로 두지 않는다.** GitHub 첨부 URL 은 바뀔 수 있고 빌드마다 원격으로
   받는다. 옮길 때 93개를 전부 `static/img/posts/` 로 내려받았다. 위키미디어는 정해진 썸네일 폭만
   허용해서 1200px 요청이 400 을 냈다 (1280px 로 받음).
4. **Pages CMS 는 기본으로 설정에 없는 front matter 를 지운다.** `settings.content.merge: true` 필수
   (안 그러면 옛 글의 `url:` 이 사라져 주소·댓글이 끊긴다).
5. **Pages CMS 는 한글 제목을 NFKD 로 슬러그화해서 자모가 분리된다.** 새 글은 영문 `slug` 를
   따로 받아 파일명·주소로 쓴다.
6. **Blowfish 는 지원 Hugo 범위가 있다** (`themes/blowfish/config.toml` 의 min/max, v3.12.0 은
   0.168.0~0.171.0). 범위 밖이면 경고만 내고 빌드는 된다. 워크플로의 `HUGO_VERSION` 을 같이 올릴 것.
7. Umami 는 Blowfish 내장 설정을 쓰되 `enableTrackEvent = false` — 켜면 페이지뷰 외 이벤트가 하나 더
   가서 이전 사이트와 집계가 달라진다.

### 로컬 실행

```bash
git submodule update --init
hugo server
```
