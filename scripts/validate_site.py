#!/usr/bin/env python3
"""bid.ainsonic.com 정적 사이트 검증 스크립트.
사용: python3 work/ainsonic-bid/scripts/validate_site.py
검사 항목: JSON 데이터(115건·필드·단가 숫자), HTML 구조·필수 고지 문구, 내부 링크·앵커·자산,
          JSON-LD 구문, 인라인 SVG XML 구문, CNAME·robots·sitemap."""
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parents[1]
errors = []
warnings = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


# ---------------- 1. products.json ----------------
data = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
items = data.get("items", [])
if data.get("count") != 115 or len(items) != 115:
    err(f"products.json: count={data.get('count')} items={len(items)} (115 기대)")
if len({i["id"] for i in items}) != len(items):
    err("products.json: 물품식별번호 중복")
req = ["id", "brand", "brandLabel", "placement", "category", "model", "regName", "price",
       "contractType", "contractEnd", "incoterm", "manufacturer", "note", "checkedAt"]
for it in items:
    for k in req:
        if k not in it or it[k] in ("", None):
            err(f"products.json #{it.get('no')} 필드 누락: {k}")
    if not isinstance(it["price"], int) or it["price"] <= 0:
        err(f"products.json #{it.get('no')} 단가 이상: {it['price']}")
    if it.get("checkedAt") != "2026-12-16":
        err(f"products.json #{it.get('no')} checkedAt={it.get('checkedAt')}")
from collections import Counter
bc = Counter(i["brand"] for i in items)
pc = Counter(i["placement"] for i in items)
if bc.get("hk-audio") != 42:
    err(f"HK Audio {bc.get('hk-audio')} != 42")
ag_main = sum(1 for i in items if i["brand"] == "audiogrid" and i["placement"] == "main")
if bc.get("audiogrid") != 36 or pc.get("led") != 6 or ag_main != 30:
    err(f"audiogrid 합계/배치 이상: {bc.get('audiogrid')} led={pc.get('led')} main={ag_main}")
if bc.get("haeun") != 37:
    err(f"해은 {bc.get('haeun')} != 37")
if pc.get("led", 0) + pc.get("main", 0) + pc.get("budget", 0) != 115:
    err("placement 합계 != 115")
ranges = {"hk-audio": (232000, 15030000), "audiogrid": (234000, 10007000), "haeun": (175000, 5200000)}
for b, (lo, hi) in ranges.items():
    xs = [i["price"] for i in items if i["brand"] == b]
    if (min(xs), max(xs)) != (lo, hi):
        err(f"{b} 단가 범위 {min(xs)}~{max(xs)} != {lo}~{hi}")
for i in items:
    if i["model"] == "YM-01" and i["incoterm"] != "납품장소 하차도":
        err("YM-01 인도조건은 납품장소 하차도여야 함")
    if i["placement"] == "led" and (i["incoterm"] != "납품장소 하차도" or i["contractEnd"] != "2029.02.28"):
        err(f"LED {i['model']} 인도조건/계약종료 이상")


# ---------------- 2. HTML 검사 ----------------
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
SELF_OK = {"path", "circle", "rect", "line", "polyline", "polygon", "stop", "use", "marker", "feGaussianBlur", "feComposite"}


class Checker(HTMLParser):
    def __init__(self, rel):
        super().__init__(convert_charrefs=True)
        self.rel = rel
        self.stack = []
        self.ids = []
        self.hrefs = []
        self.srcs = []
        self.jsonld = []
        self.in_ld = False
        self.svgs = []
        self.in_svg = False
        self.svg_buf = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        for k in ("href", "src"):
            if a.get(k):
                (self.hrefs if k == "href" else self.srcs).append(a[k])
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_ld = True
            return
        if tag == "svg":
            self.in_svg = True
            self.svg_buf = [self.get_starttag_text()]
            return
        if self.in_svg:
            self.svg_buf.append(self.get_starttag_text())
            return
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        for k in ("href", "src"):
            if a.get(k):
                (self.hrefs if k == "href" else self.srcs).append(a[k])
        if self.in_svg:
            self.svg_buf.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        if self.in_svg:
            if tag == "svg":
                self.svg_buf.append("</svg>")
                self.svgs.append("".join(self.svg_buf))
                self.in_svg = False
            else:
                self.svg_buf.append(f"</{tag}>")
            return
        if tag == "script" and self.in_ld:
            self.in_ld = False
            return
        if tag in VOID:
            return
        if not self.stack:
            err(f"{self.rel}: 닫는 태그 </{tag}> 불일치 (스택 비어 있음)")
            return
        if self.stack[-1] == tag:
            self.stack.pop()
        else:
            err(f"{self.rel}: 태그 닫힘 불일치 </{tag}> (열림 {self.stack[-1]})")
            # 복구
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                self.stack.pop()

    def handle_data(self, d):
        if self.in_svg:
            self.svg_buf.append(d)
        elif self.in_ld:
            self.jsonld.append(d)
        else:
            self.text.append(d)


html_files = sorted(p for p in ROOT.rglob("*.html") if "scripts" not in p.parts)
parsed = {}
for p in html_files:
    rel = p.relative_to(ROOT).as_posix()
    raw = p.read_text(encoding="utf-8")
    c = Checker(rel)
    c.feed(raw)
    c.close()
    if c.stack:
        err(f"{rel}: 닫히지 않은 태그 {c.stack}")
    dup = {i for i in c.ids if c.ids.count(i) > 1}
    if dup:
        err(f"{rel}: 중복 id {sorted(dup)}")
    for ld in c.jsonld:
        try:
            json.loads(ld)
        except Exception as ex:
            err(f"{rel}: JSON-LD 구문 오류 {ex}")
    for i, svg in enumerate(c.svgs):
        try:
            ET.fromstring(svg)
        except Exception as ex:
            err(f"{rel}: SVG[{i}] XML 오류 {ex}")
    parsed[rel] = {"raw": raw, "ids": set(c.ids), "hrefs": c.hrefs, "srcs": c.srcs, "text": " ".join(c.text)}

# 필수 고지·문구
for rel in ("index.html", "products/index.html", "products/hk-audio/index.html",
            "products/audiogrid/index.html", "products/haeun/index.html", "quote/index.html"):
    if rel not in parsed:
        err(f"필수 페이지 없음: {rel}")
        continue
    raw = parsed[rel]["raw"]
    plain = parsed[rel]["text"]
    if "조달청·나라장터 공식 사이트가 아닙니다" not in raw and "조달청·나라장터의 공식 사이트가 아닙니다" not in raw:
        err(f"{rel}: 조달청·나라장터 공식 사이트 아님 고지 누락")
    if "2026-12-16" not in raw:
        err(f"{rel}: 조회일 2026-12-16 표기 누락")
    if "계약자가 아닌" not in plain and "계약자가 아닙니다" not in plain:
        err(f"{rel}: 계약자 ≠ 아인소닉 고지 누락")
    if "공식 시공 파트너" in raw or "공식 시공 파트너" in plain:
        err(f"{rel}: 금지 문구 '공식 시공 파트너'")
    for bad in ("1위", "유일", "완벽", "보장"):
        if bad in plain:
            warn(f"{rel}: 최상급·보장 표현 '{bad}' 확인 필요")
    if "최고" in plain:
        for m in re.finditer(r".{0,14}최고.{0,14}", plain):
            warn(f"{rel}: '최고' 표현 확인: …{m.group(0)}…")

# index 필수 요소
idx_ids = parsed.get("index.html", {}).get("ids", set())
for need in ("homeSearch", "homeResults", "products", "solutions", "credentials", "process", "quote"):
    pass
for need in ("homeSearch", "homeResults"):
    if need not in idx_ids:
        err(f"index.html: #{need} 없음")
if "products/hk-audio/" not in parsed["index.html"]["raw"] or "products/audiogrid/" not in parsed["index.html"]["raw"] or "products/haeun/" not in parsed["index.html"]["raw"]:
    err("index.html: 브랜드 페이지 3곳 링크 누락")
if parsed["index.html"]["raw"].count("<svg") < 5:
    err("index.html: SVG 블록도 4개+ 누락")
for need in ("data-fill=\"hk-audio|main|스피커\"", "data-fill=\"hk-audio|main|브래킷\"", "data-fill=\"audiogrid|main|\"", "data-fill=\"audiogrid|led|\"", "data-fill=\"haeun|budget|\""):
    found = any(need in v["raw"] for v in parsed.values())
    if not found:
        err(f"품목 표 채우기 누락: {need}")
if "data-fill=\"haeun|budget|\"" not in parsed["products/haeun/index.html"]["raw"]:
    err("haeun 페이지: 전체 보기 표 누락")
if "data-fill=\"audiogrid|led|\"" not in parsed["products/audiogrid/index.html"]["raw"]:
    err("audiogrid 페이지: LED 탭 표 누락")
if "삼아씨디에스" not in parsed["products/audiogrid/index.html"]["text"]:
    err("audiogrid 페이지: 삼아씨디에스 검색 팁 누락")
if "오디오그리드" not in parsed["products/audiogrid/index.html"]["text"]:
    warn("audiogrid 페이지: '오디오그리드' 검색 팁 문구 확인")
if "showPrices" not in (ROOT / "js/site.js").read_text(encoding="utf-8"):
    err("site.js: 단가 공개 스위치 처리 없음")

# ---------------- 3. 링크·자산 검사 ----------------
def resolve(rel_file, target):
    base_dir = (ROOT / rel_file).parent
    path = unquote(target.split("#")[0].split("?")[0])
    if not path:
        return (ROOT / rel_file).resolve()
    if path.startswith("/"):
        return (ROOT / path.lstrip("/")).resolve()
    return (base_dir / path).resolve()


for rel, info in parsed.items():
    for h in info["hrefs"]:
        if h.startswith(("http://", "https://", "mailto:", "tel:", "data:", "javascript:")):
            continue
        if h.startswith("#"):
            anchor = h[1:]
            if anchor and anchor not in info["ids"]:
                err(f"{rel}: 같은 페이지 앵커 #{anchor} 없음")
            continue
        frag = h.split("#")[1] if "#" in h else ""
        target = resolve(rel, h)
        try:
            target.relative_to(ROOT)
        except ValueError:
            err(f"{rel}: 사이트 밖 상대 링크 {h}")
            continue
        f = target
        if f.is_dir():
            f = f / "index.html"
        if not f.exists():
            # GitHub Pages 확장자 없는 디렉터리 주소
            if target.with_suffix(".html").exists():
                f = target.with_suffix(".html")
            else:
                err(f"{rel}: 링크 대상 없음 {h}")
                continue
        if frag and f.suffix == ".html":
            trel = f.relative_to(ROOT).as_posix()
            if trel in parsed and frag not in parsed[trel]["ids"]:
                err(f"{rel}: 링크 {h} 의 앵커 #{frag} 없음")
    for s in info["srcs"]:
        if s.startswith(("http://", "https://", "data:")):
            continue
        f = resolve(rel, s)
        if not f.exists():
            err(f"{rel}: 자산 없음 {s}")

# ---------------- 4. 기타 파일 ----------------
if (ROOT / "CNAME").read_text(encoding="utf-8").strip() != "bid.ainsonic.com":
    err("CNAME 내용이 bid.ainsonic.com 이 아님")
robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
if "Sitemap: https://bid.ainsonic.com/sitemap.xml" not in robots:
    err("robots.txt: Sitemap 줄 누락")
try:
    sm = ET.parse(ROOT / "sitemap.xml")
    locs = [el.text for el in sm.getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    for u in locs:
        u2 = u.replace("https://bid.ainsonic.com/", "")
        f = ROOT / u2 / "index.html" if u2 == "" or u2.endswith("/") else ROOT / u2
        if not f.exists():
            err(f"sitemap URL 대상 파일 없음: {u}")
    if len(locs) != 6:
        warn(f"sitemap URL {len(locs)}개 (6 기대)")
except Exception as ex:
    err(f"sitemap.xml 오류: {ex}")
for f in ("llms.txt", "_config.yml", "README.md"):
    if not (ROOT / f).exists():
        warn(f"{f} 없음")
if (ROOT / "data/products.json").read_text(encoding="utf-8").find("checkedAt") == -1:
    err("products.json checkedAt 없음")

print(f"검사 파일: HTML {len(html_files)}장, 품목 {len(items)}건")
if warnings:
    print(f"\n주의 {len(warnings)}건:")
    for w in warnings:
        print("  ⚠", w)
if errors:
    print(f"\n오류 {len(errors)}건:")
    for x in errors:
        print("  ✗", x)
    sys.exit(1)
print("\n오류 없음 — 검증 통과")
