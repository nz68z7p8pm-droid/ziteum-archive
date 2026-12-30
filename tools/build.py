#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
짙음 아카이브 정적 사이트 빌더
--------------------------------
tools/posts.json (글 목록 + 요약)을 읽어 다음 파일을 생성합니다.
  - index.html   : 글 목차·요약 허브 (정적 HTML, JS 없이도 전체 목록 표시)
  - sitemap.xml  : 검색엔진 사이트맵
  - robots.txt   : 크롤링 허용 + 사이트맵 위치
  - 404.html     : GitHub Pages 404 페이지
  - og-cover.png / apple-touch-icon.png : Pillow가 있을 때만 생성

사용법:
  python3 tools/build.py
새 글을 추가할 때는 tools/posts.json에 항목을 추가한 뒤 다시 실행하세요.
"""
import html
import json
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

SITE_URL = "https://nz68z7p8pm-droid.github.io/ziteum-archive/"
BLOG_URL = "https://blog.naver.com/ziteum-"
# 글 원문 링크는 모바일 URL로 통일(2026-12-30 정책: PC 글 URL은 noindex, 모바일만 index·follow).
POST_URL_BASE = "https://m.blog.naver.com/ziteum-"
RSS_URL = "https://rss.blog.naver.com/ziteum-.xml"
SITE_NAME = "짙음 아카이브"
BLOG_NAME = "짙음, 삶을 채우는 기록"
AUTHOR = "글내음"

META_DESCRIPTION = (
    "네이버 블로그 「짙음, 삶을 채우는 기록」의 글 {n}편을 재테크·생활금융, 생활팁, "
    "교육·인사이트, 문학·서평으로 나눠 정리한 목차와 짧은 요약 허브. 연말정산·대출·보험·세금 "
    "계산부터 여행·입시 정보까지 원문 링크로 바로 이어집니다."
)
OG_DESCRIPTION = (
    "재테크·생활금융·생활팁·교육·서평 — 짙음의 글 {n}편을 한눈에 보는 목차와 짧은 요약. "
    "각 글은 원문 블로그로 바로 연결됩니다."
)
HERO_LEAD = (
    "네이버 블로그 「짙음, 삶을 채우는 기록」에 발행한 글을 재테크·생활금융, 생활팁, "
    "교육·인사이트, 문학·서평 네 갈래로 모은 목차 허브입니다. 글마다 핵심을 두어 문장으로 "
    "요약하고 원문 링크로 바로 이어집니다."
)

CATS = [
    {
        "key": "finance",
        "name": "재테크·생활금융",
        "num": "01",
        "desc": "연말정산, 대출, 보험, 세금처럼 내 돈과 직접 닿는 제도를 숫자로 계산해 정리한 글.",
    },
    {
        "key": "tips",
        "name": "생활팁·이모저모",
        "num": "02",
        "desc": "여행 준비물, 생활 도구, 주간 이슈처럼 일상에 바로 쓸 수 있는 팁과 정리글.",
    },
    {
        "key": "edu",
        "name": "교육·인사이트",
        "num": "03",
        "desc": "입시 일정과 데이터, 배움에 필요한 실전 정보.",
    },
    {
        "key": "lit",
        "name": "문학·서평",
        "num": "04",
        "desc": "소설과 책을 읽고 남긴 기록.",
    },
]

KEYWORDS = [
    ("연말정산", "연말정산"),
    ("실손보험", "실손보험"),
    ("구루링패스", "구루링"),
    ("정시 배치표", "정시"),
    ("2027 황금연휴", "황금연휴"),
    ("대중교통 소득공제", "대중교통 소득공제"),
    ("노란우산공제", "노란우산"),
    ("주담대 금리", "주담대"),
]

# 추천 시리즈 (2026-12-29 신설) — 같은 주제의 글을 묶어 허브 안에서 이어 읽게 하는 링크 블록.
# items의 각 항목은 (글 id, 제목 덮어쓰기 또는 None, 날짜 덮어쓰기 또는 None).
# posts.json에 없는 오래된 글(예: 39번째 글)은 제목·날짜를 직접 적는다.
SERIES = [
    {
        "key": "hiroshima-pass",
        "num": "01",
        "title": "히로시마 여행 교통·패스",
        "desc": "구루링패스와 히로덴 1일권, 이코카·스이카까지 — 히로시마 여행의 교통비를 먼저 정리한 묶음.",
        "items": [
            ("224535434976", None, None),
            ("224533428826", None, None),
            ("224532462586", None, None),
            ("224528863978", None, None),
            ("224522441125", None, None),
            ("224513379792", "히로시마 구루링 패스 사이트 오류 '정비 중' 해결 방법 3가지 (VPN·현지망·대체 패스)", "2026-12-12"),
        ],
    },
    {
        "key": "year-end-tax",
        "num": "02",
        "title": "2027 연말정산·세금",
        "desc": "연말정산 5단계부터 맞벌이 공제 배분, 프리랜서 원천징수 2.2%까지 숫자로 비교한 세금 묶음.",
        "items": [
            ("224520035313", None, None),
            ("224521164619", None, None),
            ("224523539336", None, None),
            ("224534859167", None, None),
            ("224532174594", None, None),
        ],
    },
    {
        "key": "jan-2027-changes",
        "num": "03",
        "title": "2027년 1월 제도·보험료",
        "desc": "1월부터 바뀌는 제도와 4대보험료·실손보험료·대출 조건을 한 번에 확인하는 묶음.",
        "items": [
            ("224528294499", None, None),
            ("224527391543", None, None),
            ("224526808449", None, None),
            ("224524067731", None, None),
            ("224520658087", None, None),
        ],
    },
    {
        "key": "japan-trip-prep",
        "num": "04",
        "title": "일본 여행 준비 실전",
        "desc": "삿포로 겨울 여행, 면세 환급, 엔화 환전, 가고시마 신칸센 할인 — 떠나기 전에 챙기는 일본 여행 묶음.",
        "items": [
            ("224526863116", None, None),
            ("224520676601", None, None),
            ("224517614420", None, None),
            ("224515640061", None, None),
        ],
    },
]


def esc(text):
    return html.escape(text, quote=True)


def load_posts():
    with open(os.path.join(HERE, "posts.json"), encoding="utf-8") as f:
        posts = json.load(f)
    posts.sort(key=lambda p: (p["date"], p.get("time", "")), reverse=True)
    return posts


def render_card(post, cat_name):
    search_text = " ".join(
        [post["title"], post["summary"], post["category"], " ".join(post.get("tags", []))]
    ).lower()
    search_text = " ".join(search_text.split())
    tags_html = "".join(
        f'<li>{esc(tag)}</li>' for tag in post.get("tags", [])
    )
    url = esc(post["url"])
    title = esc(post["title"])
    date_dot = post["date"].replace("-", ".")
    return f"""        <article class="post" id="p-{esc(post['id'])}" data-cat="{esc(post['cat'])}" data-search="{esc(search_text)}">
          <div class="post-meta">
            <time datetime="{esc(post['date'])}">{date_dot}</time>
            <span class="badge badge-{esc(post['cat'])}">{esc(post['category'])}</span>
          </div>
          <h3 class="post-title"><a href="{url}" target="_blank" rel="noopener">{title}</a></h3>
          <p class="post-summary">{esc(post['summary'])}</p>
          <div class="post-foot">
            <ul class="tags" aria-label="태그">{tags_html}</ul>
            <a class="more" href="{url}" target="_blank" rel="noopener" aria-label="{title} — 원문 보기">원문 읽기 <span aria-hidden="true">→</span></a>
          </div>
        </article>"""


def render_topics(posts):
    parts = []
    for cat in CATS:
        cat_posts = [p for p in posts if p["cat"] == cat["key"]]
        if not cat_posts:
            continue
        cards = "\n".join(render_card(p, cat["name"]) for p in cat_posts)
        parts.append(
            f"""      <section class="topic" id="{cat['key']}" aria-labelledby="h-{cat['key']}">
        <header class="topic-head">
          <span class="topic-num" aria-hidden="true">{cat['num']}</span>
          <div>
            <h2 id="h-{cat['key']}">{esc(cat['name'])} <span class="count">{len(cat_posts)}편</span></h2>
            <p>{esc(cat['desc'])}</p>
          </div>
        </header>
        <div class="posts">
{cards}
        </div>
      </section>"""
        )
    return "\n\n".join(parts)


def render_keywords():
    items = "".join(
        f'<button type="button" class="kw" data-q="{esc(q)}">{esc(label)}</button>'
        for label, q in KEYWORDS
    )
    return f'      <strong>많이 찾는 주제</strong>\n      {items}'


def render_series(posts):
    by_id = {p["id"]: p for p in posts}
    cards = []
    for s in SERIES:
        rows = []
        for item in s["items"]:
            pid, title_override, date_override = item
            post = by_id.get(pid)
            title = title_override or (post["title"] if post else None)
            date = date_override or (post["date"] if post else "")
            if not title:
                continue
            url = f"{POST_URL_BASE}/{pid}"
            time_html = ""
            if date:
                time_html = f'<time datetime="{esc(date)}">{esc(date[5:].replace("-", "."))}</time>'
            rows.append(
                f'              <li><a href="{esc(url)}" target="_blank" rel="noopener">{esc(title)}</a>{time_html}</li>'
            )
        if not rows:
            continue
        cards.append(
            f"""        <article class="series-card" id="series-{esc(s['key'])}">
          <h3><span class="series-num" aria-hidden="true">{esc(s['num'])}</span>{esc(s['title'])}</h3>
          <p class="series-desc">{esc(s['desc'])}</p>
          <ol class="series-links">
{chr(10).join(rows)}
          </ol>
        </article>"""
        )
    return f"""    <section class="series" id="series" aria-labelledby="series-title">
      <header class="series-head">
        <p class="eyebrow">추천 시리즈</p>
        <h2 id="series-title">이어서 읽는 글 묶음</h2>
        <p class="series-lead">같은 주제의 글을 시리즈별로 모았습니다. 묶음 안의 글은 원문 블로그로 바로 이어집니다.</p>
      </header>
      <div class="series-grid">
{chr(10).join(cards)}
      </div>
    </section>"""


def build_jsonld(posts, lastmod):
    meta_description = META_DESCRIPTION.format(n=len(posts))
    item_list = [
        {
            "@type": "ListItem",
            "position": i,
            "name": p["title"],
            "url": p["url"],
        }
        for i, p in enumerate(posts, 1)
    ]
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": SITE_URL + "#website",
                "url": SITE_URL,
                "name": SITE_NAME,
                "alternateName": "짙음 글 목차·요약 허브",
                "description": meta_description,
                "inLanguage": "ko-KR",
                "publisher": {"@type": "Person", "name": AUTHOR, "url": BLOG_URL},
                "about": {"@id": SITE_URL + "#blog"},
            },
            {
                "@type": "Blog",
                "@id": SITE_URL + "#blog",
                "name": BLOG_NAME + " — 글 목차·요약",
                "url": SITE_URL,
                "description": meta_description,
                "inLanguage": "ko-KR",
                "author": {"@type": "Person", "name": AUTHOR, "url": BLOG_URL},
                "publisher": {"@type": "Person", "name": AUTHOR, "url": BLOG_URL},
                "isPartOf": {"@id": SITE_URL + "#website"},
                "dateModified": lastmod,
                "hasPart": {"@id": SITE_URL + "#post-list"},
                "sameAs": [BLOG_URL, RSS_URL],
            },
            {
                "@type": "ItemList",
                "@id": SITE_URL + "#post-list",
                "name": "짙음 글 목차",
                "description": f"블로그 「짙음」 최근 발행 글 {len(posts)}편의 목차와 요약 (최신순)",
                "numberOfItems": len(posts),
                "itemListOrder": "https://schema.org/ItemListOrderDescending",
                "isPartOf": {"@id": SITE_URL + "#blog"},
                "itemListElement": item_list,
            },
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def build_index(posts):
    last_date = max(p["date"] for p in posts)
    lastmod = last_date
    last_dot = last_date.replace("-", ".")
    meta_description = META_DESCRIPTION.format(n=len(posts))
    og_description = OG_DESCRIPTION.format(n=len(posts))
    counts = {c["key"]: sum(1 for p in posts if p["cat"] == c["key"]) for c in CATS}
    chips = f'<button type="button" class="chip" data-cat="all" aria-pressed="true">전체 <span class="n">{len(posts)}</span></button>'
    for c in CATS:
        chips += (
            f'\n          <button type="button" class="chip" data-cat="{c["key"]}" '
            f'aria-pressed="false">{esc(c["name"])} <span class="n">{counts[c["key"]]}</span></button>'
        )

    jsonld = build_jsonld(posts, lastmod).replace("</", "<\\/")
    year = last_date[:4]

    doc = f"""<!doctype html>
<html lang="ko" class="no-js">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>짙음 아카이브 | 재테크·생활금융·생활팁·교육 글 목차와 요약</title>
  <meta name="description" content="{esc(meta_description)}">
  <meta name="author" content="{esc(AUTHOR)}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="theme-color" content="#f6f1e7">
  <meta name="format-detection" content="telephone=no">

  <!-- ══════════════════════════════════════════════════════════════════
       검색엔진 소유 확인 메타태그 자리 (Google Search Console · Bing · Naver)
       인증 코드를 받으면 아래 주석을 풀고 content 값만 바꿔 한 줄씩 추가한 뒤
       `python3 tools/build.py`를 다시 실행하세요. (index.html만 직접 고쳐도 됩니다)
       [적용됨] Google Search Console (2026-12-28)
  <meta name="msvalidate.01" content="BING_WEBMASTER_인증코드">
  <meta name="naver-site-verification" content="NAVER_SEARCH_ADVISOR_인증코드">
       ══════════════════════════════════════════════════════════════════ -->
  <meta name="google-site-verification" content="-6PTJTxZvxrn6MzTmyFhifqwF4Mxbca2bQdKiCdEJCI" />

  <link rel="canonical" href="{SITE_URL}">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="apple-touch-icon.png">
  <link rel="alternate" type="application/rss+xml" title="짙음 RSS" href="{RSS_URL}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@400;600;700&display=swap">
  <link rel="stylesheet" href="style.css">

  <!-- Open Graph -->
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{esc(SITE_NAME)}">
  <meta property="og:locale" content="ko_KR">
  <meta property="og:title" content="짙음 아카이브 — 글 목차·요약 허브">
  <meta property="og:description" content="{esc(og_description)}">
  <meta property="og:url" content="{SITE_URL}">
  <meta property="og:image" content="{SITE_URL}og-cover.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="짙음 아카이브 — 글 목차·요약 허브">

  <!-- Twitter / X -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="짙음 아카이브 — 글 목차·요약 허브">
  <meta name="twitter:description" content="{esc(og_description)}">
  <meta name="twitter:image" content="{SITE_URL}og-cover.png">

  <script type="application/ld+json">
{jsonld}
  </script>
</head>
<body>
  <a class="skip-link" href="#topics">본문 바로가기</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="./" aria-label="{esc(SITE_NAME)} 홈">
        <span class="brand-mark" aria-hidden="true">Z</span>
        <span class="brand-text">
          <strong>{esc(SITE_NAME)}</strong>
          <small>글 목차 · 요약 허브</small>
        </span>
      </a>
      <nav class="site-nav" aria-label="주요 메뉴">
        <a href="#series">추천 시리즈</a>
        <a href="#topics">주제별 목차</a>
        <a href="#about">소개</a>
        <a class="nav-out" href="{BLOG_URL}" target="_blank" rel="noopener">원문 블로그 ↗</a>
      </nav>
    </div>
  </header>

  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap hero-inner">
      <p class="eyebrow">네이버 블로그 「짙음」 글 목차 · 요약</p>
      <h1 id="hero-title">돈과 배움, 그리고<br><em>일상의 깊이</em>를 한눈에</h1>
      <p class="lead">{esc(HERO_LEAD)}</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="#topics">주제별 목차 보기</a>
        <a class="btn btn-ghost" href="{BLOG_URL}" target="_blank" rel="noopener">원문 블로그 가기 ↗</a>
      </div>
      <dl class="hero-stats">
        <div class="stat"><dt>수록 글</dt><dd>{len(posts)}<small>편</small></dd></div>
        <div class="stat"><dt>주제</dt><dd>{len(CATS)}<small>갈래</small></dd></div>
        <div class="stat"><dt>최신 발행</dt><dd>{last_dot}</dd></div>
        <div class="stat"><dt>운영</dt><dd>{esc(AUTHOR)}</dd></div>
      </dl>
    </div>
  </section>

  <div class="wrap keywords" aria-label="많이 찾는 주제">
{render_keywords()}
  </div>

  <div class="toolbar" role="search" aria-label="글 목록 필터">
    <div class="wrap toolbar-inner">
      <div class="chips" role="group" aria-label="주제 선택">
          {chips}
      </div>
      <div class="toolbar-right">
        <div class="search">
          <input id="q" type="search" placeholder="제목·요약·태그 검색" aria-label="글 검색" autocomplete="off" enterkeyhint="search">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.6-3.6"></path></svg>
        </div>
        <p class="result-line" id="result-line" aria-live="polite">전체 {len(posts)}편</p>
      </div>
    </div>
  </div>

  <main id="topics" class="wrap">
{render_series(posts)}

{render_topics(posts)}

    <div class="empty" id="empty" hidden>
      <p>조건에 맞는 글이 없습니다. 다른 키워드로 찾아보거나 주제를 전체로 바꿔 보세요.</p>
      <button type="button" id="reset-filter">전체 글 보기</button>
    </div>

    <section class="about" id="about" aria-labelledby="about-title">
      <h2 id="about-title">이 아카이브에 대하여</h2>
      <p>「짙음」은 돈과 배움, 그리고 일상의 깊이를 기록하는 네이버 블로그입니다. 이 페이지는 그 글들을 주제별로 찾아보기 쉽게 모은 공식 목차 허브입니다.</p>
      <div class="about-grid">
        <div class="about-card">
          <h3>전문은 원문에서</h3>
          <p>이 페이지에는 글마다 짧은 요약만 담았습니다. 전문과 이미지, 댓글은 네이버 블로그 「짙음」 원문에서 바로 볼 수 있습니다.</p>
        </div>
        <div class="about-card">
          <h3>주제별로 한눈에</h3>
          <p>돈과 생활에 바로 닿는 재테크·생활금융을 중심으로 생활팁, 교육·인사이트, 문학·서평까지 네 갈래로 묶었습니다.</p>
        </div>
        <div class="about-card">
          <h3>새 글은 곧 반영</h3>
          <p>최근 발행 글 {len(posts)}편을 최신순으로 정리했고, 새 글이 올라오면 목차와 요약을 갱신합니다. 마지막 갱신은 {last_dot}입니다.</p>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap footer-inner">
      <div class="footer-brand">
        <a class="brand" href="./" aria-label="{esc(SITE_NAME)} 홈">
          <span class="brand-mark" aria-hidden="true">Z</span>
          <span class="brand-text">
            <strong>{esc(SITE_NAME)}</strong>
            <small>글 목차 · 요약 허브</small>
          </span>
        </a>
        <p>돈과 배움, 그리고 일상의 깊이를 기록하는 네이버 블로그 「짙음」의 글 목차·요약 아카이브입니다.</p>
      </div>
      <nav class="footer-links" aria-label="바깥 링크">
        <a href="{BLOG_URL}" target="_blank" rel="noopener">원문 블로그 — blog.naver.com/ziteum-</a>
        <a href="{RSS_URL}" target="_blank" rel="noopener">네이버 블로그 RSS</a>
        <a href="sitemap.xml">사이트맵 (sitemap.xml)</a>
      </nav>
    </div>
    <div class="wrap footer-note">
      <p>© {year} 짙음 · {esc(AUTHOR)}. 본 페이지의 요약은 원문을 그대로 옮기지 않고 새로 쓴 짧은 안내이며, 모든 글의 저작권은 원저자에게 있습니다.</p>
      <p>최종 갱신 {lastmod}</p>
    </div>
  </footer>

  <script src="script.js" defer></script>
</body>
</html>
"""
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    return lastmod


def build_sitemap(lastmod):
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{SITE_URL}</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
"""
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)


def build_robots():
    text = f"""# 짙음 아카이브 — robots.txt
User-agent: *
Allow: /

User-agent: Yeti
Allow: /

User-agent: Googlebot
Allow: /

User-agent: bingbot
Allow: /

User-agent: DuckDuckBot
Allow: /

User-agent: Slurp
Allow: /

Sitemap: {SITE_URL}sitemap.xml
"""
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(text)


def build_404(lastmod):
    year = lastmod[:4]
    doc = f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>페이지를 찾을 수 없습니다 | {esc(SITE_NAME)}</title>
  <meta name="robots" content="noindex, follow">
  <link rel="icon" href="/ziteum-archive/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@400;600;700&display=swap">
  <link rel="stylesheet" href="/ziteum-archive/style.css">
</head>
<body>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="/ziteum-archive/" aria-label="{esc(SITE_NAME)} 홈">
        <span class="brand-mark" aria-hidden="true">Z</span>
        <span class="brand-text"><strong>{esc(SITE_NAME)}</strong><small>글 목차 · 요약 허브</small></span>
      </a>
      <nav class="site-nav" aria-label="주요 메뉴">
        <a class="nav-out" href="{BLOG_URL}" target="_blank" rel="noopener">원문 블로그 ↗</a>
      </nav>
    </div>
  </header>
  <main class="wrap not-found">
    <p class="eyebrow">404</p>
    <h1>페이지를 찾을 수 없습니다</h1>
    <p class="lead">주소가 바뀌었거나 지워진 페이지입니다. 글 목차 허브에서 다시 찾아보세요.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="/ziteum-archive/">글 목차로 돌아가기</a>
      <a class="btn btn-ghost" href="{BLOG_URL}" target="_blank" rel="noopener">원문 블로그 가기 ↗</a>
    </div>
  </main>
  <footer class="site-footer">
    <div class="wrap footer-note">
      <p>© {year} 짙음 · {esc(AUTHOR)}</p>
    </div>
  </footer>
</body>
</html>
"""
    with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8") as f:
        f.write(doc)


# ───────────────────────────── 이미지 (Pillow) ─────────────────────────────

SERIF_CANDIDATES = [
    "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf",
    "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.otf",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
]
SANS_CANDIDATES = [
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]


def _first_existing(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return None


def build_images(n_posts):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception as exc:  # Pillow 없으면 건너뜀
        print("Pillow 없음 — 이미지 생성을 건너뜁니다:", exc)
        return False
    serif_path = _first_existing(SERIF_CANDIDATES)
    sans_path = _first_existing(SANS_CANDIDATES)
    if not serif_path or not sans_path:
        print("한글 폰트를 찾지 못해 이미지 생성을 건너뜁니다.")
        return False

    cream = (246, 241, 231)
    cream2 = (239, 231, 216)
    ink = (34, 27, 21)
    ink2 = (77, 67, 57)
    gold = (154, 106, 46)
    gold_deep = (109, 69, 22)
    gold_line = (201, 164, 107)
    line = (211, 195, 168)

    def font(path, size):
        return ImageFont.truetype(path, size)

    # ── OG 커버 1200×630 ──
    W, H = 1200, 630
    image = Image.new("RGB", (W, H), cream)
    draw = ImageDraw.Draw(image, "RGBA")

    # 아래쪽 웜 그라데이션 띠
    for y in range(380, H):
        t = (y - 380) / (H - 380)
        c = tuple(int(cream[i] + (cream2[i] - cream[i]) * t) for i in range(3))
        draw.line([(0, y), (W, y)], fill=c)

    # 큰 흐린 Z 워터마크 (배경과 골드를 섞은 아주 옅은 톤 — 본문 글자와 겹치지 않게 오른쪽 아래로)
    draw.text((1105, 485), "Z", font=font(serif_path, 390), fill=(241, 233, 216), anchor="mm")

    # 안쪽 테두리
    draw.rounded_rectangle([34, 34, W - 34, H - 34], radius=22, outline=gold_line, width=2)

    # 골드 링 + Z 마크
    cx, cy, r = 118, 112, 34
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=gold, width=4)
    draw.text((cx, cy - 1), "Z", font=font(serif_path, 44), fill=gold_deep, anchor="mm")

    # 아이브로우 (왼쪽) · 블로그 주소 (오른쪽)
    draw.text((176, 94), "글 목차 · 요약 허브", font=font(sans_path, 30), fill=gold, anchor="la", stroke_width=1, stroke_fill=gold)
    draw.text((176, 136), "네이버 블로그 「짙음」", font=font(sans_path, 24), fill=ink2, anchor="la")
    draw.text((W - 90, 106), "blog.naver.com/ziteum-", font=font(sans_path, 24), fill=gold, anchor="ra")

    # 타이틀
    draw.text((92, 232), "짙음, 삶을 채우는 기록", font=font(serif_path, 82), fill=ink, anchor="la", stroke_width=1, stroke_fill=ink)
    draw.text((94, 348), "돈과 배움, 일상의 깊이를 주제별 목차와 요약으로", font=font(sans_path, 32), fill=ink2, anchor="la")

    # 구분선
    draw.line([(94, 428), (W - 94, 428)], fill=line, width=2)

    # 하단 정보
    draw.text((94, 462), f"글 {n_posts}편 요약", font=font(sans_path, 30), fill=gold_deep, anchor="la", stroke_width=1, stroke_fill=gold_deep)
    draw.text((94, 512), "재테크·생활금융 · 생활팁 · 교육·인사이트 · 문학·서평", font=font(sans_path, 26), fill=ink2, anchor="la")
    draw.text((W - 90, 514), "짙음 아카이브", font=font(serif_path, 26), fill=gold_deep, anchor="ra")

    image.save(os.path.join(ROOT, "og-cover.png"), optimize=True)

    # ── 애플 터치 아이콘 180×180 ──
    S = 180
    icon = Image.new("RGB", (S, S), cream)
    d = ImageDraw.Draw(icon)
    d.rectangle([0, 0, S, S], fill=cream)
    d.ellipse([S * 0.14, S * 0.14, S * 0.86, S * 0.86], outline=gold, width=8)
    d.text((S / 2, S / 2 - 2), "Z", font=font(serif_path, 86), fill=gold_deep, anchor="mm", stroke_width=1, stroke_fill=gold_deep)
    icon.save(os.path.join(ROOT, "apple-touch-icon.png"), optimize=True)
    return True


def main():
    posts = load_posts()
    lastmod = build_index(posts)
    build_sitemap(lastmod)
    build_robots()
    build_404(lastmod)
    made_images = build_images(len(posts))
    print(f"빌드 완료: 글 {len(posts)}편 · lastmod {lastmod} · 이미지 {'생성' if made_images else '건너뜀'}")


if __name__ == "__main__":
    sys.exit(main())
