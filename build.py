#!/usr/bin/env python3
"""'어쩌다 갓생' 소개(허브) 사이트 생성기.

posts.json(발행된 글 목록)을 읽어 index.html, 카테고리별 페이지, sitemap.xml,
robots.txt, .nojekyll, IndexNow 키 파일을 만든다.

사용법:
  python3 build.py                      # BASE_URL(또는 아래 기본값) 사용
  python3 build.py --base-url https://아이디.github.io/

주소가 정해지면 아래 BASE_URL 한 줄만 바꾸고 다시 실행하면 된다.
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import secrets
from pathlib import Path

# ▼ 배포 주소. 끝에 / 를 붙인다. (예: https://lasby.github.io/)
BASE_URL = os.environ.get("BASE_URL", "https://USERNAME.github.io/")

ROOT = Path(__file__).resolve().parent
POSTS_FILE = ROOT / "posts.json"
KEY_FILE = ROOT / "indexnow_key.txt"

BLOG_NAME = "어쩌다 갓생"
BLOG_URL = "https://blog.naver.com/las_by"
AUTHOR = "효율주의자"
SITE_DESC = (
    "직장인 '효율주의자'가 쓰는 네이버 블로그 '어쩌다 갓생'의 글 모음. "
    "업무 팁, 재테크, 관계와 마음, 휴식, 퇴근 후 스펙업, 사회초년생 정부 혜택 글을 주제별로 정리했습니다."
)

CATEGORY_ORDER = [
    "밥벌이 On(업무 Tip)",
    "월급 다이어트(재테크)",
    "오피스 심리학(관계·마인드)",
    "로그아웃(휴식Tip)",
    "퇴근 후 스펙업(Study)",
    "사회초년생 정부 혜택",
    "사회초년생 생활정보",
    "건강관리",
]
CATEGORY_SLUG = {
    "밥벌이 On(업무 Tip)": "work-tips",
    "월급 다이어트(재테크)": "money",
    "오피스 심리학(관계·마인드)": "office-mind",
    "로그아웃(휴식Tip)": "rest",
    "퇴근 후 스펙업(Study)": "study",
    "사회초년생 정부 혜택": "gov-benefits",
    "사회초년생 생활정보": "life-info",
    "건강관리": "health",
}
CATEGORY_DESC = {
    "밥벌이 On(업무 Tip)": "엑셀·PPT·메일·보고·회의 등 퇴근을 앞당기는 실무 팁",
    "월급 다이어트(재테크)": "월급 관리, 저축, 연말정산과 4대보험 공제 등 돈 이야기",
    "오피스 심리학(관계·마인드)": "상사·동료 관계와 실수 수습 등 직장 생활의 마음 관리",
    "로그아웃(휴식Tip)": "건강검진, 월요병, 번아웃, 피로 관리 등 퇴근 후 회복",
    "퇴근 후 스펙업(Study)": "자격증 공부, 면접, 경력기술서, 이직 준비",
    "사회초년생 정부 혜택": "연말정산 간소화 등 사회초년생이 챙길 제도와 혜택",
    "사회초년생 생활정보": "전월세·확정일자 등 사회초년생이 챙겨야 할 생활 정보",
    "건강관리": "독감 예방 등 사회초년생과 직장인이 챙길 건강 관리",
}

e = lambda s: html.escape(str(s), quote=True)


def norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\u00a0", " ")).strip()


def slug_for(cat):
    if cat in CATEGORY_SLUG:
        return CATEGORY_SLUG[cat]
    return "cat-" + str(abs(hash(cat)) % 10**8)


def load_posts():
    posts = json.loads(POSTS_FILE.read_text(encoding="utf-8"))
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()
    out, skipped = [], []
    for p in posts:
        p = dict(p)
        for k in ("title", "category", "summary"):
            p[k] = norm(p.get(k))
        d = dt.date.fromisoformat(p["date"])
        if d > today:
            skipped.append((p, "발행일이 미래"))
            continue
        if not re.match(r"^https://blog\.naver\.com/las_by/\d+$", p["url"]):
            skipped.append((p, "원문 주소 형식 오류"))
            continue
        out.append(p)
    out.sort(key=lambda p: (p.get("datetime", p["date"]), p.get("logNo", "")), reverse=True)
    return out, skipped


def fmt_date(d):
    y, m, day = d.split("-")
    return f"{y}년 {int(m)}월 {int(day)}일"


CSS = """
:root{--bg:#fbfaf7;--card:#fff;--ink:#222;--muted:#666;--line:#e6e2da;--accent:#3b6ea5;--tag:#fff4c2}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI","Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif}
a{color:var(--accent)}
.wrap{max-width:860px;margin:0 auto;padding:0 16px}
header.site{border-bottom:1px solid var(--line);background:#fff}
header.site .wrap{display:flex;justify-content:space-between;align-items:center;padding-top:14px;padding-bottom:14px;gap:12px;flex-wrap:wrap}
.brand{font-weight:800;font-size:1.15rem;color:var(--ink);text-decoration:none}
.brand small{font-weight:500;color:var(--muted);margin-left:6px}
.blog-link{font-size:.92rem}
.hero{padding:28px 0 8px}
.hero h1{font-size:1.7rem;line-height:1.35;margin:0 0 12px}
.hero p{margin:0 0 10px;color:#333}
.cats{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 6px;padding:0;list-style:none}
.cats a{display:inline-block;padding:5px 11px;border:1px solid var(--line);border-radius:999px;background:#fff;text-decoration:none;font-size:.9rem;color:#333}
section.cat{margin:34px 0}
section.cat h2{font-size:1.3rem;margin:0 0 4px;padding-bottom:6px;border-bottom:2px solid var(--ink)}
section.cat h2 a{color:inherit;text-decoration:none}
section.cat .cdesc{margin:6px 0 12px;color:var(--muted);font-size:.93rem}
ul.posts{list-style:none;margin:0;padding:0;display:grid;gap:10px}
ul.posts li{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
ul.posts h3{font-size:1.03rem;line-height:1.45;margin:0 0 4px}
ul.posts h3 a{color:var(--ink);text-decoration:none}
ul.posts h3 a:hover{text-decoration:underline}
.meta{font-size:.85rem;color:var(--muted);margin:0 0 4px}
.meta .cat-label{background:var(--tag);color:#5a4a00;border-radius:4px;padding:1px 6px;margin-left:6px}
.sum{margin:0;color:#333;font-size:.95rem}
.more{margin:26px 0 10px}
footer{margin-top:40px;border-top:1px solid var(--line);background:#fff;color:var(--muted);font-size:.88rem}
footer .wrap{padding-top:16px;padding-bottom:22px}
@media (max-width:480px){.hero h1{font-size:1.4rem}body{font-size:15px}}
""".strip()


def page(base, path, title, desc, body, jsonld):
    canonical = base + path
    ld = json.dumps(jsonld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="google-site-verification" content="2myq7FeGPSV-Vq7zlKj-Eycqn_0k-KJ_dmdIVtWk4zk">
<meta name="msvalidate.01" content="8A90D7B40048D15D336BF57665651C3A">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(BLOG_NAME)} 글 모음">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canonical)}">
<meta name="twitter:card" content="summary">
<link rel="stylesheet" href="{"" if not path or "/" not in path else "../"}style.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="{e(base)}">{e(BLOG_NAME)}<small>글 모음</small></a>
<a class="blog-link" href="{BLOG_URL}">네이버 블로그 바로가기 →</a>
</div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">
<p>이 사이트는 네이버 블로그 <a href="{BLOG_URL}">{e(BLOG_NAME)}</a>({e(AUTHOR)})의 글 목록과 짧은 소개만 모아 둔 곳입니다. 원문 전체는 네이버 블로그에 있습니다.</p>
</div></footer>
</body>
</html>
"""


def post_item(p, show_cat=False):
    cat = f'<span class="cat-label">{e(p["category"])}</span>' if show_cat else ""
    return (
        f'<li><h3><a href="{e(p["url"])}">{e(p["title"])}</a></h3>'
        f'<p class="meta"><time datetime="{e(p["date"])}">{fmt_date(p["date"])}</time>{cat}</p>'
        f'<p class="sum">{e(p["summary"])}</p></li>'
    )


def item_list(posts, name):
    return {
        "@type": "ItemList",
        "name": name,
        "numberOfItems": len(posts),
        "itemListOrder": "https://schema.org/ItemListOrderDescending",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "url": p["url"],
                "name": p["title"],
                "item": {
                    "@type": "BlogPosting",
                    "headline": p["title"],
                    "url": p["url"],
                    "datePublished": p.get("datetime", p["date"]),
                    "description": p["summary"],
                    "articleSection": p["category"],
                    "author": {"@type": "Person", "name": AUTHOR},
                    "isPartOf": {"@type": "Blog", "name": BLOG_NAME, "url": BLOG_URL},
                },
            }
            for i, p in enumerate(posts)
        ],
    }


def group(posts):
    cats = {}
    for p in posts:
        cats.setdefault(p["category"] or "기타", []).append(p)
    order = [c for c in CATEGORY_ORDER if c in cats] + [c for c in cats if c not in CATEGORY_ORDER]
    return [(c, cats[c]) for c in order]


def ensure_key():
    if KEY_FILE.exists():
        key = KEY_FILE.read_text(encoding="utf-8").strip()
        if re.fullmatch(r"[0-9a-f]{32}", key):
            return key
    key = secrets.token_hex(16)
    KEY_FILE.write_text(key + "\n", encoding="utf-8")
    return key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default=BASE_URL)
    args = ap.parse_args()
    base = args.base_url.rstrip("/") + "/"

    posts, skipped = load_posts()
    groups = group(posts)
    pages = []  # (path, lastmod)

    # 이전 빌드의 카테고리 페이지 정리
    cat_dir = ROOT / "category"
    if cat_dir.exists():
        for f in cat_dir.glob("*.html"):
            f.unlink()
    cat_dir.mkdir(exist_ok=True)

    nav = "<ul class=\"cats\">" + "".join(
        f'<li><a href="#c-{slug_for(c)}">{e(c)} ({len(ps)})</a></li>' for c, ps in groups
    ) + "</ul>"

    newest = posts[0]["date"] if posts else ""
    intro = f"""<section class="hero">
<h1>{e(BLOG_NAME)} | 직장인 {e(AUTHOR)}의 네이버 블로그 글 모음</h1>
<p>안녕하세요, 직장인 {e(AUTHOR)}입니다. 네이버 블로그 <a href="{BLOG_URL}">{e(BLOG_NAME)}</a>에서는 긴 출퇴근과 바쁜 업무 속에서 시간을 아끼는 방법을 기록하고 있습니다. 업무 팁, 월급과 세금, 직장 관계, 휴식, 퇴근 후 공부, 사회초년생 정부 혜택까지 주제별로 글을 씁니다.</p>
<p>이곳은 블로그에 올라온 글을 주제별로 모아 제목과 짧은 소개를 보여 드리는 목록 페이지입니다. 제목을 누르면 네이버 블로그 원문으로 이동합니다. 현재 발행된 글은 {len(posts)}편입니다.</p>
<p><a href="{BLOG_URL}">네이버 블로그 '{e(BLOG_NAME)}' 홈으로 가기</a></p>
{nav}
</section>"""

    sections = []
    for c, ps in groups:
        slug = slug_for(c)
        items = "\n".join(post_item(p) for p in ps)
        sections.append(
            f'<section class="cat" id="c-{slug}">\n<h2><a href="{e(base)}category/{slug}.html">{e(c)}</a></h2>\n'
            f'<p class="cdesc">{e(CATEGORY_DESC.get(c, ""))}</p>\n<ul class="posts">\n{items}\n</ul>\n</section>'
        )
        # 카테고리 페이지
        cpath = f"category/{slug}.html"
        ctitle = f"{c} 글 모음 | {BLOG_NAME} 네이버 블로그"
        cdesc = f"네이버 블로그 '{BLOG_NAME}'의 '{c}' 글 {len(ps)}편 목록. {CATEGORY_DESC.get(c, '')}. 제목을 누르면 원문으로 이동합니다."
        cbody = (
            f'<p class="more"><a href="{e(base)}">← 전체 글 모음</a></p>\n'
            f'<section class="cat"><h2>{e(c)}</h2><p class="cdesc">{e(CATEGORY_DESC.get(c, ""))}</p>\n'
            f'<ul class="posts">\n' + "\n".join(post_item(p) for p in ps) + "\n</ul></section>"
        )
        cld = {
            "@context": "https://schema.org",
            "@graph": [
                {"@type": "WebSite", "name": f"{BLOG_NAME} 글 모음", "url": base, "inLanguage": "ko"},
                {
                    "@type": "CollectionPage",
                    "name": ctitle,
                    "url": base + cpath,
                    "inLanguage": "ko",
                    "mainEntity": item_list(ps, c),
                },
            ],
        }
        (ROOT / cpath).write_text(page(base, cpath, ctitle, cdesc, cbody, cld), encoding="utf-8")
        pages.append((cpath, ps[0]["date"]))

    title = f"{BLOG_NAME} 글 모음 | 직장인 {AUTHOR}의 업무 팁·재테크·커리어 네이버 블로그"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "name": f"{BLOG_NAME} 글 모음",
                "url": base,
                "description": SITE_DESC,
                "inLanguage": "ko",
                "about": {"@type": "Blog", "name": BLOG_NAME, "url": BLOG_URL},
            },
            item_list(posts, f"{BLOG_NAME} 발행 글 목록"),
        ],
    }
    (ROOT / "index.html").write_text(
        page(base, "", title, SITE_DESC, intro + "\n" + "\n".join(sections), ld), encoding="utf-8"
    )
    pages.insert(0, ("", newest))

    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, lm in pages:
        sm.append(f"  <url><loc>{e(base + path)}</loc><lastmod>{lm}</lastmod></url>")
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")

    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n", encoding="utf-8"
    )
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    (ROOT / "style.css").write_text(CSS + "\n", encoding="utf-8")

    key = ensure_key()
    for old in ROOT.glob("*.txt"):
        if old.name != KEY_FILE.name and re.fullmatch(r"[0-9a-f]{32}\.txt", old.name) and old.read_text().strip() != key:
            old.unlink()
    (ROOT / f"{key}.txt").write_text(key, encoding="utf-8")

    print(f"base: {base}")
    print(f"posts: {len(posts)}")
    for c, ps in groups:
        print(f"  {c}: {len(ps)}")
    for p, why in skipped:
        print(f"skipped: {p.get('logNo')} {why}")
    print(f"indexnow key: {key}")


if __name__ == "__main__":
    main()
