# 결정 기록

## 2026-12 Jekyll(Chirpy) → Hugo + 자체 레이아웃

**왜**: Chirpy 디자인에 질렸다. 기성 테마를 실제 글로 얹어 비교해 봤지만 전부 탈락:
- Blowfish: 다크 톤이 글과 안 어울렸고, 썸네일을 600px·전폭으로 늘려서 뭉개졌다.
- Congo / astro-erudite: 깔끔하지만 원하는 느낌(회사 기술블로그)이 아니었다.
원한 건 카카오페이 기술블로그처럼 "메인 글 하나 + 아래 2~3열 카드". 이 구조의 기성 테마는
신생(별 0)이거나 이미지를 전폭으로 늘리는 것뿐이라, 테마 없이 `layouts/` 에 직접 짰다.
의존성이 Hugo 하나라 테마 업데이트로 깨질 일이 없다.

**글쓰기**: Pages CMS (app.pagescms.org) 로 웹에서 쓴다. 설정은 `.pages.yml`.

### 구조

- 글: `content/posts/*.md` / 이미지: `static/img/posts/`
- 레이아웃: `layouts/` (home·section·term·taxonomy·page·404 + `_partials/`), 스타일: `assets/css/`
  (1-main.css 디자인, 2-chroma.css 코드 하이라이트 — 파일명 순서로 합쳐진다)
- 설정: `config/_default/` (hugo·languages.ko·menus.ko·markup). 사이트 값은 hugo.toml `[params]`
- 홈 맨 위 글: front matter `featured: true` 중 최신, 없으면 최신 글
- 댓글: `layouts/page.html` 의 utterances (pathname 매핑)
- 배포: `.github/workflows/hugo.yml` → GitHub Pages (main 푸시 시)
- 일회성 변환 스크립트: `tools/migrate_from_jekyll.py` (다시 돌릴 일 없음, 기록용)

### 발견한 함정

1. **옛 주소는 추측하지 말고 sitemap 에서 가져온다.** Jekyll 은 파일명 슬러그의 공백을 `-` 로
   바꾸는 등 규칙이 다르다("그래도, 내일은 아닐거야" → `그래도,-내일은-아닐거야`). 옮긴 93개 글은
   front matter `url:` 로 실제 옛 주소를 고정했다. utterances 가 pathname 으로 이슈를 찾기 때문에
   주소가 바뀌면 댓글이 끊긴다. 옛 `/page2/`~`/page10/` 은 `/posts/` 로 리다이렉트.
2. **대표 이미지는 "리소스"(resources.Get)로 처리해야 자르고 줄일 수 있는데, `static/` 의 파일은
   리소스가 아니다.** `static/img` 를 `assets/img` 로도 마운트했다 (`hugo.toml` 의 module.mounts).
3. **대표 이미지를 외부 URL 로 두지 않는다.** GitHub 첨부 URL 은 바뀔 수 있고 빌드마다 원격으로
   받는다. 옮길 때 93개를 전부 `static/img/posts/` 로 내려받았다. 위키미디어는 정해진 썸네일 폭만
   허용해서 1200px 요청이 400 을 냈다 (1280px 로 받음).
4. **Pages CMS 는 기본으로 설정에 없는 front matter 를 지운다.** `settings.content.merge: true` 필수
   (안 그러면 옛 글의 `url:` 이 사라져 주소·댓글이 끊긴다).
5. **Pages CMS 는 한글 제목을 NFKD 로 슬러그화해서 자모가 분리된다.** 그래서 파일명은 날짜·시각으로만
   만들고, 주소는 Hugo 가 제목에서 만든다(`/posts/:slug/` 는 slug 가 없으면 제목). 영문 주소 칸은
   번거롭다고 해서 뺐다. 대가: 발행 뒤 제목을 바꾸면 주소가 바뀌어 댓글이 끊긴다 → 그때만 `url:` 고정.
6. **옛 썸네일 대부분이 512px 안팎이다.** 원본보다 크게 늘리면 뭉개진다(Blowfish 에서 겪음).
   `layouts/_partials/functions/thumb.html` 은 요청 폭이 원본보다 크면 원본 폭에서 잘라만 낸다.
   카드 4:3, 메인 글 4:3, 공유 미리보기 1200×630(jpg — 카카오톡 미리보기가 webp 를 못 읽을 수 있음).
7. Umami 는 `hugo.IsProduction` 일 때만 넣는다. `hugo server` 로 보는 동안 집계가 오염되지 않게.
8. **휴대폰 사진은 EXIF 회전 정보로만 세워져 있다.** 브라우저는 원본을 알아서 돌리지만 Hugo 가 잘라
   만든 썸네일은 EXIF 가 빠져 눕는다("어쩌다 퇴사"). `thumb.html` 에서 자르기 전에
   `images.AutoOrient` 를 건다. 옮길 때 93개 중 이 한 장만 해당(Orientation=6).

9. **이전할 때 옛 사이트 `<head>` 에 직접 박힌 추적 코드를 전부 옮겼는지 확인할 것.** Umami 만 옮기고
   `hit.kmapshot.com` 숨김 배지(방문 카운터)를 빠뜨려 이틀간 카운트가 끊겼다. 지금은 `layouts/baseof.html`
   맨 아래에 있다 (Umami 는 `_partials/head.html`). 둘 다 프로덕션 빌드에만 들어간다.

### 로컬 실행

```bash
hugo server
```
