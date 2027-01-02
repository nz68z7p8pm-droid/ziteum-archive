# 짙음 아카이브 — 글 목차 · 요약 허브

네이버 블로그 **「짙음, 삶을 채우는 기록」** (<https://blog.naver.com/ziteum->)에 발행한 글을
주제별로 모아 짧은 요약과 원문 링크로 정리한 정적 HTML 아카이브입니다.

- 라이브 주소: <https://nz68z7p8pm-droid.github.io/ziteum-archive/>
- 주제: 재테크·생활금융 / 생활팁·이모저모 / 교육·인사이트 / 문학·서평
- 수록: 최근 발행 글 67편 (최신순, 원문 복사 없이 새로 쓴 2문장 요약) + 추천 시리즈 묶음 4개(§추천 시리즈)
- 원문 링크: 글·시리즈의 모든 원문 링크는 모바일 URL(`https://m.blog.naver.com/ziteum-/<logNo>`)을 씁니다(PC 글 URL은 `noindex`, 모바일만 `index·follow`). 블로그 홈 링크만 `https://blog.naver.com/ziteum-`.
- 디자인: 웜 에디토리얼 톤, 모바일 반응형, 외부 JS 라이브러리 없음

## 폴더 구성

| 파일 | 설명 |
| --- | --- |
| `index.html` | 글 목차·요약 허브 (빌드 결과 — 직접 고쳐도 되지만 `tools/build.py`로 다시 만들 수 있음) |
| `style.css` | 웜 에디토리얼 스타일시트 |
| `script.js` | 주제 필터 + 제목·요약·태그 검색 (의존성 없음, JS가 없어도 전체 목록 표시) |
| `sitemap.xml` · `robots.txt` | 검색엔진용 사이트맵·크롤링 규칙 |
| `404.html` | GitHub Pages 404 페이지 |
| `og-cover.png` · `apple-touch-icon.png` · `favicon.svg` | 대표 이미지·아이콘 |
| `tools/posts.json` | 글 목록 데이터 (제목·카테고리·날짜·링크·요약·태그) |
| `tools/build.py` | `posts.json` → `index.html`·`sitemap.xml`·`robots.txt`·`404.html`·이미지 생성 |
| `.nojekyll` | GitHub Pages에서 Jekyll 처리 없이 정적 파일 그대로 서빙 |

## 새 글 반영하기

1. Naver RSS(<https://rss.blog.naver.com/ziteum-.xml>)를 확인하거나 새 글의 `logNo`를 확인합니다.
2. `tools/posts.json` 맨 앞(또는 아무 곳)에 항목을 추가합니다.

   ```json
   {
     "id": "224532462586",
     "title": "글 제목",
     "category": "재테크·생활금융",
     "cat": "finance",
     "date": "2026-12-27",
     "time": "13:38",
     "url": "https://m.blog.naver.com/ziteum-/224532462586",
     "summary": "원문을 그대로 옮기지 않은 1~2문장 요약.",
     "tags": ["키워드1", "키워드2", "키워드3"]
   }
   ```

   `cat` 값: `finance`(재테크·생활금융) · `tips`(생활팁·이모저모) · `edu`(교육·인사이트) · `lit`(문학·서평)

3. 빌드 후 커밋·푸시합니다.

   ```bash
   python3 tools/build.py
   git add -A && git commit -m "글 N편 추가" && git push
   ```

   (이미지는 Pillow와 한글 폰트가 있을 때만 다시 생성되고, 없으면 건너뜁니다.)

   **추천 시리즈**(`index.html` 상단의 「이어서 읽는 글 묶음」)는 `tools/build.py`의 `SERIES` 목록에서 글 id만 고쳐 관리합니다.
   `posts.json`에 없는 오래된 글은 `("logNo", "글 제목", "YYYY-MM-DD")`처럼 제목·날짜를 직접 적습니다.

## 검색엔진 소유 확인 메타태그 (Google Search Console · Bing · Naver)

`index.html`의 `<head>`에 주석 처리된 자리가 있습니다. 인증 코드를 받으면
`tools/build.py`의 같은 주석 블록에서 해당 줄의 주석을 풀고 `content` 값만 바꾼 뒤
`python3 tools/build.py`를 다시 실행하세요. (재빌드 계획이 없으면 `index.html`을 직접 고쳐도 됩니다.)

```html
<meta name="google-site-verification" content="실제 인증 코드">
<meta name="msvalidate.01" content="실제 인증 코드">
<meta name="naver-site-verification" content="실제 인증 코드">
```

## IndexNow 키 파일

`2ae1ccb33e5a114b609edcd29150573a.txt` 는 IndexNow(Bing·Naver·Yandex·Seznam 등) 소유 확인용 키 파일입니다. 내용은 키 한 줄이며, `tools/build.py`는 이 파일을 건드리지 않습니다(재빌드해도 유지). 키 파일은 사이트 루트(`/ziteum-archive/`) 아래 URL에만 유효하므로 경로를 옮기지 마세요.

## 개인정보 원칙

이 공개 페이지에는 공개 활동명(**글내음**)과 공개 블로그 주소만 씁니다.
본명·전화번호·주소·개인 계정 등 개인정보는 일절 넣지 않습니다.
