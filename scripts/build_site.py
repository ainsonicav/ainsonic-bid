#!/usr/bin/env python3
"""bid.ainsonic.com 정적 사이트 HTML 생성 스크립트.
실행: python3 work/ainsonic-bid/scripts/build_site.py
데이터: data/products.json (115건) — 표·검색·견적 폼은 브라우저에서 이 파일을 읽는다."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://bid.ainsonic.com/"
PRICE_DATE = "2026-12-16"


def e(s):
    return html.escape(str(s), quote=True)


def price(text, brand):
    """단가 공개 스위치(data/products.json showPrices)로 숨길 수 있는 정적 단가 표기."""
    return (f'<span class="price-val" data-price-brand="{brand}">{text}</span>'
            f'<span class="price-alt" data-price-brand="{brand}">견적 문의</span>')


PRICE_NOTE = ('<span class="price-note-on">표시 단가는 2026-12-16 나라장터 종합쇼핑몰 표시 단가입니다. '
              '계약 갱신·단가 조정으로 달라질 수 있습니다.</span>'
              '<span class="price-note-off">현재 단가 표시는 비공개로 설정되어 있으며, 견적 요청 시 최신 단가를 안내드립니다.</span>')


# ---------------------------------------------------------------- SVG 블록도 (직접 작성)
def _defs(mid):
    return (f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="8.2" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#4F7091"/></marker></defs>')


def sbox(x, y, w, h, title, sub=None, sub2=None, kind="core"):
    fills = {
        "core": ("#E2F5F4", "#11ADAC"),
        "warn": ("#FFF4E2", "#E3B46A"),
        "neutral": ("#F4F8FB", "#B9CCDD"),
        "white": ("#FFFFFF", "#C9D8E6"),
    }
    fill, stroke = fills[kind]
    cx = x + w / 2
    n = (1 if sub else 0) + (1 if sub2 else 0)
    if n == 0:
        ty = y + h / 2 + 5
        texts = f'<text x="{cx:.1f}" y="{ty:.1f}" text-anchor="middle" font-size="15" font-weight="700" fill="#102A4D">{e(title)}</text>'
    elif n == 1:
        ty, sy = y + h / 2 - 3, y + h / 2 + 14
        texts = (f'<text x="{cx:.1f}" y="{ty:.1f}" text-anchor="middle" font-size="15" font-weight="700" fill="#102A4D">{e(title)}</text>'
                 f'<text x="{cx:.1f}" y="{sy:.1f}" text-anchor="middle" font-size="12" fill="#526B85">{e(sub)}</text>')
    else:
        ty, sy, s2y = y + h / 2 - 10, y + h / 2 + 6, y + h / 2 + 21
        texts = (f'<text x="{cx:.1f}" y="{ty:.1f}" text-anchor="middle" font-size="15" font-weight="700" fill="#102A4D">{e(title)}</text>'
                 f'<text x="{cx:.1f}" y="{sy:.1f}" text-anchor="middle" font-size="12" fill="#526B85">{e(sub)}</text>'
                 f'<text x="{cx:.1f}" y="{s2y:.1f}" text-anchor="middle" font-size="12" fill="#526B85">{e(sub2)}</text>')
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>'
            f'{texts}')


def sarr(d, mid):
    return f'<path d="{d}" fill="none" stroke="#4F7091" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" marker-end="url(#{mid})"/>'


def sline(d):
    return f'<path d="{d}" fill="none" stroke="#4F7091" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'


def slabel(x, y, text, size=12.5, fill="#526B85", anchor="start", weight="500"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}">{e(text)}</text>'


SVG_FONT = " font-family=\"'IBM Plex Sans KR','Pretendard',sans-serif\""


def svg_gym():
    m = "arGym"
    s = [f'<svg viewBox="0 0 680 318" role="img" aria-label="체육관 시스템 블록도: 음원·마이크, 믹서·프리앰프, 2채널 앰프를 거쳐 관중석 좌우 2존의 VR2-11214 스피커 4통으로 연결되는 구성"{SVG_FONT}>']
    s.append(_defs(m))
    s.append(slabel(16, 26, "음원 → 2채널 앰프 → 관중석 2존 (각 2통) — HK Audio 제조사 제안 요약 · 아인소닉 재구성", 12))
    s.append(sbox(16, 112, 112, 62, "음원·마이크", "현장 입력", kind="neutral"))
    s.append(sbox(154, 112, 120, 62, "믹서·프리앰프", "입력 선택·레벨", kind="neutral"))
    s.append(sbox(300, 112, 146, 62, "앰프 2채널", "Lab.gruppen IPD 2400", "조달 미등록 · 별도 견적", kind="warn"))
    s.append(sbox(484, 22, 182, 78, "VR2-11214 ×2", "관중석 Zone 1·2", "조달 등록 스피커", kind="core"))
    s.append(sbox(484, 182, 182, 78, "VR2-11214 ×2", "관중석 Zone 3·4", "조달 등록 스피커", kind="core"))
    s.append(sarr("M128,143 H150", m))
    s.append(sarr("M274,143 H296", m))
    s.append(sarr("M446,132 H464 V61 H480", m))
    s.append(sarr("M446,154 H464 V221 H480", m))
    s.append(slabel(16, 284, "부속: U Bracket VR 11214 ×4 (조달 등록 브래킷 #35)", 12))
    s.append(slabel(16, 302, "출력·수량은 제조사 공개 시스템 제안 기준. 조달 단가는 2026-12-16 조회.", 11, "#5A6E84"))
    s.append('</svg>')
    return "".join(s)


def svg_theater():
    m = "arThe"
    s = [f'<svg viewBox="0 0 680 340" role="img" aria-label="극장 시스템 블록도: 음원·콘솔과 2채널 앰프에서 센터 클러스터 VR2-11210 3통, 갤러리 딜레이 VR2-10810 4통, 로비 VR2-10810 4통으로 나뉘는 구성"{SVG_FONT}>']
    s.append(_defs(m))
    s.append(slabel(16, 26, "본당·갤러리·로비 3구역 — HK Audio VORTIS 제안 요약", 12))
    s.append(sbox(16, 122, 114, 62, "음원·콘솔", "무대·재생 음원", kind="neutral"))
    s.append(sbox(162, 122, 150, 62, "앰프 2채널 ×2", "Lab.gruppen IPD 2400", "조달 미등록 · 별도 견적", kind="warn"))
    s.append(sbox(392, 18, 274, 76, "센터 클러스터 VR2-11210 ×3", "Cluster Plate + 확장 플레이트", "조달 등록 스피커·브래킷", kind="core"))
    s.append(sbox(392, 116, 274, 76, "갤러리 딜레이 VR2-10810 ×4", "후방 갤러리 구역", "조달 등록 스피커", kind="core"))
    s.append(sbox(392, 214, 274, 76, "로비 VR2-10810 ×4", "로비·입구 구역", "조달 등록 스피커", kind="core"))
    s.append(sarr("M130,153 H158", m))
    s.append(sarr("M312,143 H344 V56 H388", m))
    s.append(sarr("M312,153 H388", m))
    s.append(sarr("M312,163 H344 V252 H388", m))
    s.append(slabel(16, 312, "센터 3통은 Cluster Plate VORTIS (2) 0°/10° + 확장 플레이트로 조립합니다.", 12))
    s.append(slabel(16, 330, "제조사 제안의 서브우퍼(IL 115 Sub)와 앰프는 조달 미등록으로 별도 견적입니다.", 11, "#5A6E84"))
    s.append('</svg>')
    return "".join(s)


def svg_school():
    m = "arSch"
    s = [f'<svg viewBox="0 0 700 372" role="img" aria-label="학교 전관방송 블록도: 리모트 마이크 T15, 컨트롤러 S1608, 매트릭스 S0816, 앰프 S1400이 교실·운동장·식당 등 8원화 방송 구역으로 연결되는 구성"{SVG_FONT}>']
    s.append(_defs(m))
    s.append(slabel(16, 20, "교육기관 전관방송 — 8원화 방송 (삼아씨디에스 AudioGrid 카달로그 요약 · 아인소닉 재구성)", 12))
    s.append(sbox(14, 32, 152, 58, "T15 리모트마이크", "×2 · DATA 방식", kind="core"))
    s.append(sbox(214, 32, 180, 58, "S1608 컨트롤러", "16채널 메인", kind="core"))
    s.append(sbox(452, 32, 156, 58, "S0816 매트릭스", "스피커 16 · 라인체커", kind="core"))
    s.append(sbox(14, 128, 152, 50, "S48 소프트웨어", "기본", kind="core"))
    s.append(sbox(214, 128, 180, 50, "S11 전원공급장치", "8채널 · 배터리 충전 포함", kind="core"))
    s.append(sbox(452, 132, 156, 58, "S1400 앰프", "4ch × 350W · 100V", kind="core"))
    s.append(sbox(150, 254, 266, 80, "교실 · 교무실 · 교장실", "1·2·3학년 8원화 방송", "교무실·실험실·교장실 포함", kind="neutral"))
    s.append(sbox(436, 254, 248, 80, "운동장 · 식당 · 실험실", "예약방송(시험·종소리)", "비상방송 · 일반방송", kind="neutral"))
    s.append(sarr("M166,61 H210", m))
    s.append(sline("M166,153 H188 V90"))
    s.append(sarr("M188,90 V92 H210", m))
    s.append(sarr("M304,128 V92", m))
    s.append(sarr("M394,61 H448", m))
    s.append(sarr("M530,90 V128", m))
    s.append(sline("M530,190 V218"))
    s.append(sarr("M283,218 V250", m))
    s.append(sarr("M530,218 V250", m))
    s.append(sline("M283,218 H530"))
    s.append(slabel(16, 356, "S1608 · S0816 · S1400 · S11 · T15 · S48 모두 조달 등록 30품목 안에 있습니다. 스피커는 현장 구성입니다.", 12))
    s.append('</svg>')
    return "".join(s)


def svg_office():
    m = "arOff"
    s = [f'<svg viewBox="0 0 700 372" role="img" aria-label="관공서·상업시설 전관방송 블록도: 리모트 마이크 T15, 컨트롤러 S1608 2대, 매트릭스 S0816, 앰프 S1400 2대가 회의실·로비·주차장·체육관 등 구역으로 연결되는 구성"{SVG_FONT}>']
    s.append(_defs(m))
    s.append(slabel(16, 20, "관공서·상업시설 전관방송 — 회의실·로비·주차장 다원화 방송 (삼아씨디에스 카달로그 요약)", 12))
    s.append(sbox(14, 32, 152, 58, "T15 리모트마이크", "×2 · 우선순위 관제", kind="core"))
    s.append(sbox(210, 32, 184, 58, "S1608 컨트롤러", "×2 · 16채널 입력·8채널 출력", kind="core"))
    s.append(sbox(446, 32, 160, 58, "S0816 매트릭스", "×1 · 스피커 16", kind="core"))
    s.append(sbox(14, 128, 152, 50, "S48 소프트웨어", "기본", kind="core"))
    s.append(sbox(446, 132, 160, 58, "S1400 앰프", "×2 · 4ch × 350W · 100V", kind="core"))
    s.append(sbox(128, 254, 244, 82, "회의실 #1·#2 · 복도", "로비 · 화장실", "회의실 2실 포함 다원화 방송", kind="neutral"))
    s.append(sbox(404, 254, 280, 82, "식당 · 주차장 · 체육관 · 숙소", "7~10존 다원화 방송", "P형·R형 화재 수신반 연동(카달로그 기준)", kind="neutral"))
    s.append(sarr("M166,61 H206", m))
    s.append(sline("M166,153 H188 V90"))
    s.append(sarr("M188,90 V92 H206", m))
    s.append(sarr("M394,61 H442", m))
    s.append(sarr("M526,90 V128", m))
    s.append(sline("M526,190 V218"))
    s.append(sarr("M250,218 V250", m))
    s.append(sarr("M526,218 V250", m))
    s.append(sline("M250,218 H526"))
    s.append(slabel(16, 356, "7~10존 다원화 방송, T15 우선순위 관제방송, 화재 시 층별 비상방송 대응 구성입니다.", 12))
    s.append('</svg>')
    return "".join(s)


def svg_audiogrid_block():
    m = "arAG"
    s = [f'<svg viewBox="0 0 760 290" role="img" aria-label="AudioGrid 시스템 블록도: T15 리모트 마이크, S1608 컨트롤러, S0816 매트릭스, 앰프, 스피커와 전원공급장치 S11, 소프트웨어 S48, 옵션모듈 13종의 연결 구성"{SVG_FONT}>']
    s.append(_defs(m))
    s.append(slabel(14, 22, "AudioGrid 시스템 구성 — 컨트롤러 · 매트릭스 · 전원 · 앰프 · 옵션모듈 · 리모트 마이크 (아인소닉 재구성)", 12))
    s.append(sbox(8, 36, 148, 60, "T15 리모트마이크", "DATA 방식", kind="core"))
    s.append(sbox(164, 36, 156, 60, "S1608 컨트롤러", "16채널 · S08은 8채널", kind="core"))
    s.append(sbox(346, 36, 150, 60, "S0816 매트릭스", "16 · 라인체커", kind="core"))
    s.append(sbox(522, 36, 108, 60, "앰프 9종", "100V 라인", kind="core"))
    s.append(sbox(646, 36, 102, 60, "스피커", "현장 구성", kind="neutral"))
    s.append(sbox(8, 140, 148, 50, "S48 소프트웨어", "기본 · TTS", kind="core"))
    s.append(sbox(164, 140, 156, 50, "S11 전원공급장치", "8채널", kind="core"))
    s.append(sbox(346, 140, 150, 50, "옵션모듈 13종", "입력·출력·통신 등", kind="core"))
    s.append(sbox(522, 140, 108, 50, "S01 냉각팬", "랙 부속", kind="core"))
    s.append(sarr("M156,66 H160", m))
    s.append(sarr("M320,66 H342", m))
    s.append(sarr("M496,66 H518", m))
    s.append(sarr("M630,66 H642", m))
    s.append(sarr("M242,140 V100", m))
    s.append(sarr("M421,140 V100", m))
    s.append(sarr("M82,140 V120 H164 V98", m))
    s.append(slabel(14, 228, "조달 등록 30품목: 비상유닛 15(컨트롤러·옵션모듈 13) · 오디오앰프 9 · 오디오믹서 2 · 매트릭스로직유닛 1", 12))
    s.append(slabel(14, 248, "리모트앰프 1(T15) · 전원공급장치 1(S11) · 냉각팬 1(S01). 앰프 9종은 모두 100V 라인 방식입니다.", 12))
    s.append(slabel(14, 272, "저임피던스 스피커용 앰프는 조달 등록 품목에 없어 별도 견적으로 안내드립니다.", 11, "#5A6E84"))
    s.append('</svg>')
    return "".join(s)


def svg_hk_block():
    m = "arHK"
    s = [f'<svg viewBox="0 0 760 280" role="img" aria-label="HK Audio 구성 개념 블록도: 음원·마이크와 저임피던스 앰프에서 메인 VR2 스피커, CONTOUR X CX 보조 스피커, CS·CF 서브우퍼로 연결되는 구성"{SVG_FONT}>']
    s.append(_defs(m))
    s.append(slabel(14, 22, "강당·체육관·시청각실 구성 개념 (아인소닉 제안) — 조달 등록 스피커 + 별도 앰프", 12))
    s.append(sbox(12, 106, 118, 60, "음원·마이크", "현장 입력", kind="neutral"))
    s.append(sbox(164, 102, 158, 68, "저임피던스 앰프", "별도 견적", "조달 등록 품목에 없음", kind="warn"))
    s.append(sbox(448, 12, 300, 78, "메인 — VR2 시리즈", "VR2-10810 / 11210 / 11510", "VR2-11214 / 11514 / 21214 · U Bracket VR 등 대응", kind="core"))
    s.append(sbox(448, 101, 300, 78, "보조 — CONTOUR X CX 계열", "CX 8 · CX 12 · CX 15 (L/R 별도 품목)", "TB-X8 · TB-XNQ 틸트 브래킷", kind="core"))
    s.append(sbox(448, 190, 300, 78, "서브 — CS / CF 계열", "CS 118 · CS 218 · CF 118", "C-GSA · CRF-PB/60/80 프레임", kind="core"))
    s.append(sarr("M130,136 H160", m))
    s.append(sarr("M322,124 H380 V52 H444", m))
    s.append(sarr("M322,136 H444", m))
    s.append(sarr("M322,148 H380 V228 H444", m))
    s.append('</svg>')
    return "".join(s)


# ---------------------------------------------------------------- 공통 레이아웃
def head(title, desc, path, base, jsonld="", extra_head=""):
    canonical = SITE + path
    og_title = title
    tags = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
        f'<title>{e(title)}</title>',
        f'<meta name="description" content="{e(desc)}">',
        f'<link rel="canonical" href="{canonical}">',
        f'<link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml">',
        f'<link rel="icon" href="{base}assets/favicon.png" type="image/png" sizes="64x64">',
        f'<link rel="apple-touch-icon" href="{base}assets/apple-touch-icon.png">',
        f'<meta name="theme-color" content="#102A4D">',
        f'<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="아인소닉 조달·공공">',
        f'<meta property="og:title" content="{e(og_title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:url" content="{canonical}">',
        f'<meta property="og:image" content="{SITE}assets/og.jpg">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if jsonld:
        tags.append(f'<script type="application/ld+json">{jsonld}</script>')
    tags.append('<link rel="preconnect" href="https://fonts.googleapis.com">')
    tags.append('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>')
    tags.append('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Montserrat:wght@600;700&display=swap">')
    tags.append(f'<link rel="stylesheet" href="{base}css/site.css">')
    if extra_head:
        tags.append(extra_head)
    return "\n".join(tags)


def header(base, active=""):
    def act(k):
        return ' class="active"' if active == k else ''
    return f'''<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="nav" id="nav">
  <div class="wrap">
    <a class="brand" href="{base}" aria-label="아인소닉 조달·공공 홈">
      <img src="{base}assets/mark.svg" alt="" width="38" height="38">
      <span class="brand-text"><b class="brand-name">AINSONIC</b><small class="brand-sub">조달·공공 PROCUREMENT</small></span>
    </a>
    <nav class="nav-links" id="menu" aria-label="주 메뉴">
      <a href="{base}products/"{act('products')}>조달 제품</a>
      <a href="{base}#solutions">용도별 구성</a>
      <a href="{base}#credentials">사업자·실적</a>
      <a href="{base}#process">조달 절차</a>
      <a class="btn btn-main btn-sm nav-cta" href="{base}quote/"{act('quote')}>견적·견본 요청</a>
    </nav>
    <button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="menu" aria-label="메뉴 열기">
      <svg class="bars" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
      <svg class="x" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>
    </button>
  </div>
</header>'''


def footer(base):
    return f'''<footer class="footer">
  <div class="wrap">
    <div class="footer-top">
      <div>
        <div class="fbrand"><img src="{base}assets/mark.svg" alt="" width="34" height="34"><div><b>AINSONIC</b><small>조달·공공 PROCUREMENT</small></div></div>
        <p style="margin-bottom:12px">학교·관공서·공공기관의 음향·영상 조달 등록 품목 안내와 설치·시공·사후관리 상담을 제공합니다.</p>
        <div class="notice-dark"><b>조달청·나라장터 공식 사이트가 아닙니다.</b> 이 사이트는 (주)아인소닉이 운영하는 안내 페이지입니다. 조달 등록 정보와 단가는 2026-12-16 나라장터 종합쇼핑몰 공개 정보 기준이며, 계약 갱신·단가 조정으로 달라질 수 있습니다.</div>
      </div>
      <div>
        <h4>조달 등록 제품</h4>
        <ul>
          <li><a href="{base}products/">조달 등록 제품 전체 (115품목)</a></li>
          <li><a href="{base}products/hk-audio/">HK Audio — 42품목</a></li>
          <li><a href="{base}products/audiogrid/">AudioGrid 전관방송 — 30품목</a></li>
          <li><a href="{base}products/audiogrid/#led">LED 안내전광판 — 6품목</a></li>
          <li><a href="{base}products/haeun/">유한해은 — 예산 맞춤 대안 37품목</a></li>
          <li><a href="{base}quote/">견적·견본 요청</a></li>
        </ul>
      </div>
      <div>
        <h4>사업자 정보</h4>
        <ul>
          <li>(주)아인소닉 · 대표 박인호</li>
          <li>사업자등록번호 750-11-00912</li>
          <li>경기도 안산시 상록구 예술광장1로 115, 상가동 106호</li>
          <li>TEL <a href="tel:01035996733">010-3599-6733</a></li>
          <li><a href="mailto:ainsonicav@gmail.com">ainsonicav@gmail.com</a></li>
          <li><a href="https://www.ainsonic.com/" rel="noopener">www.ainsonic.com</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <div class="cross">교회·어린이집·기업 회의실 상담 → <a href="https://www.ainsonic.com/" rel="noopener">www.ainsonic.com</a></div>
      <div>계약 구조: 물품 계약자(제조·공급) 삼아씨디에스 유한회사(775-81-00985) · (유)해은(368-81-02825) / 설치·시공·사후관리 상담 (주)아인소닉. (주)아인소닉은 나라장터 종합쇼핑몰 계약자가 아닙니다.</div>
      <div>© 2026 AINSONIC · <a href="https://www.ainsonic.com/privacy.html" rel="noopener">개인정보처리방침</a> · 조회 기준일 2026-12-16</div>
    </div>
  </div>
</footer>'''


def page(title, desc, path, base, body, active="", jsonld="", body_attrs=""):
    return f'''<!doctype html>
<html lang="ko">
<head>
{head(title, desc, path, base, jsonld)}
</head>
<body data-base="{base}"{(' ' + body_attrs) if body_attrs else ''}>
{header(base, active)}
{body}
{footer(base)}
<script src="{base}js/site.js" defer></script>
</body>
</html>
'''


def jsonld(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


INDEX_FAQ = [
    ("조달 등록 제품인가요?",
     "이 사이트에 정리한 115품목은 2026-12-16 나라장터 종합쇼핑몰 조회 기준으로 등록이 확인된 물품입니다. 품목별 조달 구분(다수공급자계약·제3자단가계약 등), 계약종료일, 식별번호를 표에 표기했습니다. 품목마다 조건이 다르므로 표를 확인해 주세요."),
    ("물품 계약자와 설치 업체는 어디인가요?",
     "물품 계약자(제조·공급)는 삼아씨디에스 유한회사(775-81-00985)와 (유)해은(368-81-02825)입니다. (주)아인소닉은 계약자가 아닌 설치·시공·사후관리 상담 업체입니다. 물품 계약은 조달 등록 계약자와, 설치·시공은 아인소닉과 진행하시면 됩니다."),
    ("AudioGrid는 왜 '오디오그리드'로 검색되지 않나요?",
     "종합쇼핑몰 등록 품명의 브랜드 자리가 계약자명 '삼아씨디에스'로 등록되어 있어 '삼아씨디에스'로만 검색됩니다. 쇼핑몰에서 '삼아씨디에스'를 검색하시거나 이 사이트의 식별번호(예: S1608 = 25003193)를 알려 주세요."),
    ("표시된 단가는 변동되나요?",
     "표시 단가는 2026-12-16 나라장터 종합쇼핑몰 표시 단가입니다. 계약 갱신·단가 조정으로 달라질 수 있으므로 견적 요청 시점의 단가를 다시 확인해 안내드립니다."),
    ("견적요청서는 어디로 보내나요?",
     "견적·견본 요청 페이지(/quote/) 양식 또는 이메일 ainsonicav@gmail.com 으로 보내주시면 견적서로 회신드립니다. 사업자등록증과 보유 등록 서류·실적 등 요청하신 서류를 첨부합니다. 회신 기한은 접수 시 안내드립니다."),
    ("설치 후 관리는 어떻게 되나요?",
     "설치·세팅·시운전 후 사용자 교육과 설치 후 점검 일정을 안내드립니다. 유지관리 범위와 조건은 계약 시 정해 안내드립니다."),
]


def faq_html(items):
    out = ['<div class="faq">']
    for q, a in items:
        out.append(f'<details><summary>{e(q)}</summary><div class="a"><p>{e(a)}</p></div></details>')
    out.append('</div>')
    return "\n".join(out)


def faq_ld(items, path):
    return {
        "@type": "FAQPage",
        "@id": SITE + path + "#faq",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in items
        ],
    }


# ---------------------------------------------------------------- 홈
def build_index():
    path = ""
    desc = ("아인소닉 조달·공공 — 나라장터 종합쇼핑몰 조달 등록 품목 115개(삼아씨디에스 HK Audio 42·AudioGrid 30·LED 6, "
            "유한해은 37)의 조달 구분·식별번호·단가(2026-12-16 조회)를 공개합니다. 계약자는 삼아씨디에스 유한회사와 (유)해은이며, "
            "(주)아인소닉은 설치·시공·사후관리 상담을 맡습니다.")
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Service",
                "@id": SITE + "#service",
                "name": "학교·관공서 AV 조달 등록 제품 안내 및 설치·시공 상담",
                "serviceType": "AV 장비 설치·시공·사후관리 상담",
                "provider": {"@id": "https://www.ainsonic.com/#business"},
                "areaServed": "대한민국",
                "url": SITE,
                "description": desc,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "아인소닉 조달·공공", "item": SITE}
                ],
            },
            faq_ld(INDEX_FAQ, path),
        ],
    }

    body = f'''<main id="main">
<section class="hero" id="top">
  <div class="wrap">
    <p class="eyebrow">AINSONIC PROCUREMENT · SCHOOL &amp; PUBLIC AV</p>
    <h1>조달 등록 품목 115개, 계약단가 그대로.<br><em>설치·튜닝·사후관리</em>는 아인소닉이 합니다.</h1>
    <p class="lead">학교·관공서·공공기관의 음향·영상 납품을 위해, 나라장터 종합쇼핑몰에 등록된 삼아씨디에스(HK&nbsp;Audio·AudioGrid)와 유한해은의 115개 품목을 한곳에 정리했습니다. 품목별 조달 구분·식별번호·단가를 먼저 확인하고, 세 번의 클릭으로 같은 구성의 견적을 요청하실 수 있습니다.</p>
    <div class="hero-cta">
      <a class="btn btn-main" href="#search">조달 등록 제품 검색</a>
      <a class="btn btn-ghost" href="#solutions">용도별 구성 보기</a>
      <a class="btn btn-ghost" href="quote/">견적·견본 요청</a>
    </div>
    <div class="hero-strip">
      <div><b>조달 등록 115품목</b><span>HK Audio 42 · AudioGrid 30 · LED 6 · 해은 37</span></div>
      <div><b>계약자 (제조·공급)</b><span>삼아씨디에스 유한회사 · (유)해은</span></div>
      <div><b>설치·시공·사후관리 상담</b><span>(주)아인소닉 — 계약자가 아닙니다</span></div>
      <div><b>조회일 2026-12-16</b><span>나라장터 종합쇼핑몰 공개 정보 기준</span></div>
    </div>
  </div>
</section>

<section class="sec" id="products" style="padding-top:34px">
  <div class="wrap">
    <div class="notice">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16.5v.01"/></svg>
      <div><b>계약 구조 안내</b> — 아래 품목은 나라장터 종합쇼핑몰에 등록된 물품입니다. 계약자(제조·공급사)는 <b>삼아씨디에스 유한회사</b>와 <b>(유)해은</b>이며, <b>(주)아인소닉은 계약자가 아닌 설치·시공·사후관리 업체</b>입니다. 물품 계약은 조달 등록 계약자와, 설치·시공은 아인소닉과 진행하시면 됩니다.</div>
    </div>

    <div class="sec-head" style="margin-top:44px">
      <p class="eyebrow">REGISTERED PRODUCTS</p>
      <h2>주력 조달 등록 제품</h2>
      <p>첫 화면에서 조달 가능 여부와 설치 역할을 먼저 확인하실 수 있도록, 주력 2개 라인과 예산 맞춤 대안을 나눠 정리했습니다.</p>
    </div>

    <div class="cards2">
      <article class="bcard">
        <span class="tag">주력 ① · 삼아사운드</span>
        <h3>HK Audio</h3>
        <p class="legal">계약자(제조·공급) 삼아씨디에스 유한회사 · 원산지 독일 · 세부품명 스피커(5216151201) 20 · 브래킷(3116259801) 22</p>
        <div class="metrics">
          <div class="metric"><b>조달 등록</b><span>42품목 (스피커 20 · 브래킷 22)</span></div>
          <div class="metric"><b>조달 구분</b><span>다수공급자계약(MAS)</span></div>
          <div class="metric"><b>계약종료 · 인도조건</b><span>~2027.09.30<br>현장설치도 · 납품기한 60일</span></div>
          <div class="metric"><b>단가 범위 (2026-12-16)</b><span class="mono">{price('232,000 ~ 15,030,000원', 'hk-audio')}</span></div>
        </div>
        <ul class="models" aria-label="대표 모델"><li>VR2-10810</li><li>VR2-11210</li><li>CX 12 L</li><li>C 10</li><li>CS 218</li></ul>
        <div class="actions">
          <a class="btn btn-main" href="products/hk-audio/">HK Audio 42품목 보기 →</a>
          <a class="btn btn-outline" href="quote/?brand=hk-audio">견적 요청</a>
        </div>
      </article>

      <article class="bcard">
        <span class="tag">주력 ② · 삼아씨디에스</span>
        <h3>AudioGrid 전관방송</h3>
        <p class="legal">계약자(제조·공급) 삼아씨디에스 유한회사(775-81-00985) · 원산지 대한민국 · 같은 계약자 LED 안내전광판 6품목 별도 탭</p>
        <div class="metrics">
          <div class="metric"><b>조달 등록</b><span>전관방송 30 + LED 6품목</span></div>
          <div class="metric"><b>조달 구분</b><span>다수공급자계약(MAS)</span></div>
          <div class="metric"><b>계약종료 · 인도조건</b><span>~2027.09.30 (LED ~2029.02.28)<br>현장설치도</span></div>
          <div class="metric"><b>단가 범위 (2026-12-16)</b><span class="mono">{price('234,000 ~ 10,007,000원', 'audiogrid')}</span></div>
        </div>
        <ul class="models" aria-label="대표 모델"><li>S1608</li><li>S0816</li><li>S1400</li><li>T15</li><li>S48</li></ul>
        <div class="actions">
          <a class="btn btn-main" href="products/audiogrid/">AudioGrid 30품목 보기 →</a>
          <a class="btn btn-outline" href="quote/?brand=audiogrid">견적 요청</a>
        </div>
      </article>
    </div>

    <section class="budget" aria-label="예산 맞춤 대안 유한해은">
      <div>
        <span class="tag">예산 맞춤 대안</span>
        <h3>유한해은 — 조달 등록 37품목</h3>
        <p>예산이 먼저 정해진 현장을 위해, 낮은 가격대부터 시작해 폭넓은 예산 구간을 덮는 유한해은((유)해은) 라인을 함께 소개합니다. 스피커(HERTZ)·앰프(Amplisys)·믹서(Audio-Hertz)·이퀄라이저(DSP-Hertz)·마이크(YM) 37개 품목이 나라장터 종합쇼핑몰에 등록(제3자단가계약·우선(의무)구매대상)되어 있으며, 품목명 ‘해은’으로 검색하실 수 있습니다.</p>
      </div>
      <div class="side">
        <dl>
          <dt>품목 수</dt><dd>37 (스피커 26 · 앰프 6 · 믹서 2 · 이퀄라이저 2 · 마이크 1)</dd>
          <dt>조달 구분</dt><dd>제3자단가계약(다수공급자계약) · 우선(의무)구매대상</dd>
          <dt>단가 범위</dt><dd class="mono">{price('175,000 ~ 5,200,000원', 'haeun')}</dd>
          <dt>계약종료 · 인도조건</dt><dd>2027.09.30 · 현장설치도 (YM-01만 하차도)</dd>
        </dl>
        <a class="btn btn-outline btn-block" href="products/haeun/">유한해은 37품목 보기 →</a>
      </div>
    </section>
  </div>
</section>

<section class="sec alt" id="search">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">SEARCH · 115 ITEMS</p>
      <h2>조달 등록 품목 통합 검색</h2>
      <p>모델명, 조달 등록 품명, 식별번호, 브랜드로 찾습니다. ‘오디오그리드’·‘전관방송’·‘전광판’·‘해은’ 같은 별칭 검색도 됩니다.</p>
    </div>
    <div class="search-panel">
      <div class="search-row">
        <div class="search-field">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
          <input id="homeSearch" type="search" placeholder="예: S1608, VR2-10810, 25003193, 삼아씨디에스, 해은" aria-label="조달 등록 품목 검색" autocomplete="off">
        </div>
        <a class="btn btn-navy" href="products/">전체 목록 →</a>
      </div>
      <div class="chips">
        <span>빠른 검색</span>
        <button type="button" data-search-chip="S1608">S1608</button>
        <button type="button" data-search-chip="VR2-10810">VR2-10810</button>
        <button type="button" data-search-chip="25003193">25003193</button>
        <button type="button" data-search-chip="전관방송">전관방송</button>
        <button type="button" data-search-chip="전광판">전광판</button>
        <button type="button" data-search-chip="해은">해은</button>
      </div>
      <div class="search-meta"><span id="homeMeta" role="status" aria-live="polite"></span><a id="homeMore" href="products/" hidden>전체 보기 →</a></div>
      <div id="homeResults" class="result-list"></div>
    </div>
  </div>
</section>

<section class="sec" id="solutions">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">APPLICATION DIAGRAMS</p>
      <h2>용도별 추천 구성 — 시스템 블록도</h2>
      <p>제조사·공급사 공개 자료의 구성을 요약해 아인소닉이 직접 그린 블록도입니다(제조사 도면 복제 아님). 실제 현장은 실사 후 모델·수량을 조정합니다. 조달 등록 품목은 조달 단가 기준, 조달 미등록 품목은 별도 견적으로 안내드립니다.</p>
    </div>
    <div class="dia-legend">
      <span><i style="background:#E2F5F4;border:1px solid #11ADAC"></i>조달 등록 품목</span>
      <span><i style="background:#FFF4E2;border:1px solid #E3B46A"></i>조달 미등록(별도 견적)</span>
      <span><i style="background:#F4F8FB;border:1px solid #B9CCDD"></i>음원·구역 등 주변 요소</span>
      <span>모바일에서는 블록도를 좌우로 밀어 크게 볼 수 있습니다.</span>
    </div>
    <div class="sol-grid">
      <article class="sol">
        <div class="sol-head"><h3>체육관 · 실내 스포츠홀</h3></div>
        <p class="sol-sub">HK Audio VORTIS 2 계열 — 제조사 시스템 제안 요약</p>
        <div class="diagram">{svg_gym()}</div>
        <ul class="models-list">
          <li><span class="dot"></span><span><b>VR2-11214 ×4</b> (관중석 2존 × 2통) · <b>U Bracket VR 11214 ×4</b> — 조달 등록 스피커·브래킷</span></li>
          <li><span class="dot"></span><span>앰프 2채널(Lab.gruppen IPD 2400) — 조달 미등록 · 별도 견적</span></li>
          <li><span class="dot"></span><span>대공간 시공 사례(아호른 슈포르트파르크)는 VR2-11210 다수 + VR2-10810 100V 조합 — 같은 계열 조달 품목으로 대응</span></li>
        </ul>
        <p class="note">제조사 브로셔의 1세대 VR 11214 제안을 조달 등록 후속 기종 VR2-11214 기준으로 정리했습니다. 실제 수량·모델은 실사 후 확정합니다.</p>
        <div class="actions"><a class="btn btn-main btn-sm" href="quote/?brand=hk-audio&amp;item=VR2-11214&amp;id=25696817">이 구성 견적 요청 →</a></div>
      </article>

      <article class="sol">
        <div class="sol-head"><h3>극장 · 공연장</h3></div>
        <p class="sol-sub">HK Audio VORTIS 2 — 본당·갤러리·로비 3구역 제조사 제안 요약</p>
        <div class="diagram">{svg_theater()}</div>
        <ul class="models-list">
          <li><span class="dot"></span><span><b>VR2-11210 ×3</b> (센터 클러스터) · <b>VR2-10810 ×4</b> (갤러리 딜레이) · <b>VR2-10810 ×4</b> (로비) — 조달 등록 스피커</span></li>
          <li><span class="dot"></span><span>클러스터 부속: Cluster Plate VORTIS (2) 0°/10° + 확장 플레이트 — 조달 등록 브래킷</span></li>
          <li><span class="dot"></span><span>앰프 IPD 2400 ×2, 서브우퍼 IL 115 Sub ×2 — 조달 미등록 · 별도 견적</span></li>
        </ul>
        <p class="note">3통 이상 클러스터는 플레이트와 확장 플레이트를 함께 씁니다. 실제 수량·모델은 실사 후 확정합니다.</p>
        <div class="actions"><a class="btn btn-main btn-sm" href="quote/?brand=hk-audio&amp;item=VR2-11210&amp;id=25696816">이 구성 견적 요청 →</a></div>
      </article>

      <article class="sol">
        <div class="sol-head"><h3>학교 · 교육기관</h3></div>
        <p class="sol-sub">AudioGrid 전관방송 — 8원화 방송 제조사 어플리케이션 요약</p>
        <div class="diagram">{svg_school()}</div>
        <ul class="models-list">
          <li><span class="dot"></span><span><b>S1608 ×1 · S0816 ×1 · S1400 ×1 · S11 ×1 · T15 ×2 · S48</b> — 전량 조달 등록(AudioGrid 30품목 내)</span></li>
          <li><span class="dot"></span><span>존 구성: 1·2·3학년 / 교무실 / 실험실 / 교장실 / 운동장 / 식당 (8원화), 예약·비상·일반·리모트 방송</span></li>
          <li><span class="dot"></span><span>학교 강당·공연장은 HK Audio COSMO C 6·C 8·C 10 + CF 118 + CONTOUR X CX 딜레이 조합이 제조사 공개 사례의 기본형</span></li>
        </ul>
        <p class="note">스피커는 현장 구성이며 조달 등록 목록에 포함되지 않습니다. 실제 존·수량은 실사 후 확정합니다.</p>
        <div class="actions"><a class="btn btn-main btn-sm" href="quote/?brand=audiogrid&amp;item=S1608&amp;id=25003193">이 구성 견적 요청 →</a></div>
      </article>

      <article class="sol">
        <div class="sol-head"><h3>관공서 · 상업시설</h3></div>
        <p class="sol-sub">AudioGrid 전관방송 — 회의실·로비·주차장 다원화 방송 요약</p>
        <div class="diagram">{svg_office()}</div>
        <ul class="models-list">
          <li><span class="dot"></span><span><b>S1608 ×2 · S0816 ×1 · S1400 ×2 · T15 ×2 · S48</b> — 전량 조달 등록(AudioGrid 30품목 내)</span></li>
          <li><span class="dot"></span><span>존 구성(카달로그): 회의실 #1·#2 / 복도·화장실 / 로비 / 식당·주차장 / 체육관(GYM)·숙소 등 7~10존</span></li>
          <li><span class="dot"></span><span>T15 우선순위 관제방송, 화재 시 건물·층별 비상방송, P형·R형 수신반 연결</span></li>
        </ul>
        <p class="note">관공서 회의실 단독 구성은 제조사 공개 자료가 없어, 위 구성을 바탕으로 현장 실사 후 별도 설계합니다.</p>
        <div class="actions"><a class="btn btn-main btn-sm" href="quote/?brand=audiogrid&amp;item=S1608&amp;id=25003193">이 구성 견적 요청 →</a></div>
      </article>
    </div>
  </div>
</section>

<section class="sec alt" id="flow">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">3-CLICK QUOTE FLOW</p>
      <h2>3클릭 견적 동선 — “조달 가능 + 설치 가능” 확인부터 견적 요청까지</h2>
      <p>확인만 원하시는 담당자는 첫 화면(클릭 0)에서 조달 확인 카드로 이미 확인을 마치실 수 있습니다. 견적 요청까지 세 번의 클릭이면 됩니다.</p>
    </div>
    <div class="flow">
      <div class="flow-step">
        <span class="click">CLICK 0 · 도착</span>
        <h3>첫 화면 조달 확인 카드</h3>
        <p>등록처(나라장터 종합쇼핑몰)·조달 구분·계약종료·인도조건·계약자·아인소닉의 설치 역할을 스크롤 전에 확인합니다.</p>
      </div>
      <div class="flow-step">
        <span class="click">CLICK 1 · 브랜드 카드</span>
        <h3>HK Audio 또는 AudioGrid 페이지</h3>
        <p>주력 카드를 눌러 대표 모델의 규격·단가·식별번호와 브랜드별 조달 확인 카드, 구성 블록도를 봅니다.</p>
      </div>
      <div class="flow-step">
        <span class="click">CLICK 2 · 품목 확인</span>
        <h3>전체 품목 표 또는 통합 검색</h3>
        <p>브랜드 페이지 표에서 조달 등록 품명·식별번호·단가를 확인하거나, 홈 검색창에 모델명을 한 번 입력합니다.</p>
      </div>
      <div class="flow-step">
        <span class="click">CLICK 3 · 견적 요청</span>
        <h3>[견적 요청] → 자동 채움</h3>
        <p>행 오른쪽 버튼을 누르면 견적 폼에 브랜드·모델·식별번호·단가·계약자가 자동으로 채워집니다. 수량·설치 장소·희망 납기만 입력하시면 됩니다.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="credentials">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">COMPANY &amp; CREDENTIALS</p>
      <h2>사업자 정보와 납품 실적</h2>
      <p>확인된 정보만 적었습니다. 자격·등록 서류와 실적증명서는 보유·발급 가능 여부를 확인해 견적 회신 시 첨부합니다.</p>
    </div>
    <div class="fact-grid">
      <div class="panel">
        <h3>사업자 정보</h3>
        <dl class="kv">
          <dt>상호</dt><dd>(주)아인소닉</dd>
          <dt>대표</dt><dd>박인호</dd>
          <dt>사업자등록번호</dt><dd class="mono">750-11-00912</dd>
          <dt>주소</dt><dd>경기도 안산시 상록구 예술광장1로 115, 상가동 106호</dd>
          <dt>전화</dt><dd><a href="tel:01035996733">010-3599-6733</a></dd>
          <dt>이메일</dt><dd><a href="mailto:ainsonicav@gmail.com">ainsonicav@gmail.com</a></dd>
          <dt>홈페이지</dt><dd><a href="https://www.ainsonic.com/" rel="noopener">www.ainsonic.com</a></dd>
          <dt>조달 계약자</dt><dd>삼아씨디에스 유한회사(775-81-00985) · (유)해은(368-81-02825)<br><span class="muted small">(주)아인소닉은 종합쇼핑몰 계약자가 아닌 설치·시공·사후관리 상담 업체입니다.</span></dd>
        </dl>
        <ul class="check-list" style="margin-top:18px">
          <li>현장 실사 → 배선·랙 → 설치·지향 설정 → 튜닝·시운전 → 사용자 교육 → 설치 후 점검</li>
          <li>전북 지역 현장에서 (유)해은과 시공 협력 경험</li>
          <li>수도권·경기 현장 설치·시공 상담</li>
        </ul>
      </div>
      <div class="panel">
        <h3>납품 실적 <span class="muted small" style="font-weight:400">— 보유 기록 기준</span></h3>
        <div class="table-wrap" style="border-radius:10px">
          <table class="tbl tbl-compact" style="min-width:440px">
            <thead><tr><th scope="col">구분</th><th scope="col">기관·기업</th><th scope="col">내용</th><th scope="col">연도</th></tr></thead>
            <tbody>
              <tr><td>공공·기관</td><td>한국전력 국제원자력대학원대학교</td><td>음향·영상장비 납품·설치</td><td class="mono">2019~</td></tr>
              <tr><td>공공·기관</td><td>경남유아교육원</td><td>대강당 음향·영상 시스템 공사</td><td class="mono">2023</td></tr>
              <tr><td>공공·기관</td><td>부산시청</td><td>화상회의시스템 유지보수</td><td class="mono">2016</td></tr>
              <tr><td>공공·기관</td><td>군 교육기관</td><td>음향장비 납품·교체</td><td class="mono">2023</td></tr>
              <tr><td>공공·기관</td><td>군 사령부</td><td>사이버네트워크센터 음향기기 설치</td><td class="mono">2019</td></tr>
              <tr><td>기업</td><td>삼성전기</td><td>회의실 AV·CCTV 설치 및 유지보수</td><td class="mono">2020~</td></tr>
              <tr><td>기업</td><td>SK케미칼</td><td>화상회의 시스템 구축</td><td class="mono">2024</td></tr>
              <tr><td>기업</td><td>SK어드밴스드</td><td>영상시스템 설치</td><td class="mono">2023</td></tr>
              <tr><td>기업</td><td>LG헬로비전</td><td>CCTV 시스템 설치</td><td class="mono">2022</td></tr>
              <tr><td>기업</td><td>진해연세병원</td><td>주차관제 시스템</td><td class="mono">2017</td></tr>
              <tr><td>기업</td><td>LG전자</td><td>영상장비 구매·설치</td><td class="mono">2016</td></tr>
              <tr><td>기업</td><td>두산모트롤</td><td>영상장비 유지보수</td><td class="mono">2015</td></tr>
            </tbody>
          </table>
        </div>
        <p class="small muted" style="margin-top:10px">기관·기업명과 연도는 보유 기록 기준입니다. 상세 실적증명서 발급 가능 여부와 공개 범위는 요청 시 확인해 안내드립니다.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec alt" id="process">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">PROCUREMENT PROCESS</p>
      <h2>조달 절차 — 요청 접수부터 검수·정산까지</h2>
      <p>나라장터 견적요청·입찰공고, 학교장터 요청, 이메일 견적요청서 모두 같은 순서로 진행합니다.</p>
    </div>
    <ol class="process">
      <li><b>요청 접수</b><span>나라장터·학교장터 요청 확인 또는 이메일·견적 폼 접수</span></li>
      <li><b>서류·규격 검토</b><span>공고문·규격서·과업지시서 확인, 품목·수량·납기 확인 및 필요 시 질의</span></li>
      <li><b>견적서 회신</b><span>조달 등록 품목은 계약단가 기준, 설치·시공은 범위를 나눠 견적서 작성. 사업자등록증·보유 등록증·실적 첨부</span></li>
      <li><b>계약·납품·설치</b><span>계약 체결 후 납품·시공, 현장 실사·배선·세팅·시운전</span></li>
      <li><b>검수·정산</b><span>발주기관 검수 후 세금계산서 발행</span></li>
    </ol>
    <div class="callout"><b>견적요청서(과업지시서)를 이메일로 보내주시면</b> 견적서 양식에 사업자등록증과 보유 등록증·실적을 첨부해 회신합니다. 세부 절차와 회신 기한은 접수 시 확인해 안내드립니다. 이메일 <a href="mailto:ainsonicav@gmail.com">ainsonicav@gmail.com</a> · 전화 <a href="tel:01035996733">010-3599-6733</a>.</div>
  </div>
</section>

<section class="sec" id="faq">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">FAQ</p>
      <h2>자주 묻는 질문</h2>
    </div>
    {faq_html(INDEX_FAQ)}
  </div>
</section>

<section class="sec alt" id="contact">
  <div class="wrap">
    <div class="cta-band">
      <div>
        <h2>견적요청서를 보내주시면 조달 등록 단가 기준으로 회신드립니다</h2>
        <p>품명·수량·납기·설치 장소를 알려주시면 조달 등록 품목은 계약단가 기준으로, 설치·시공은 범위를 나눠 견적서로 안내드립니다.</p>
      </div>
      <div class="actions">
        <a class="btn btn-main" href="quote/">견적·견본 요청 →</a>
        <a class="btn btn-ghost" href="mailto:ainsonicav@gmail.com">이메일 보내기</a>
      </div>
    </div>
  </div>
</section>
</main>'''
    return page("학교·관공서 AV 조달 등록 제품 115품목 | 아인소닉 조달·공공", desc, path, "./", body, jsonld=jsonld(ld))


# ---------------------------------------------------------------- 상품 통합 목록
def build_products_index():
    path = "products/"
    desc = ("나라장터 종합쇼핑몰 조달 등록 품목 115개 통합 목록·검색 — HK Audio 42, 삼아씨디에스 AudioGrid 30·LED 6, "
            "유한해은 37. 모델명·식별번호·단가·계약종료일을 확인하고 바로 견적을 요청하세요. (2026-12-16 조회)")
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "아인소닉 조달·공공", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "조달 등록 제품", "item": SITE + "products/"},
            ]},
        ],
    }
    body = f'''<main id="main">
<section class="page-head">
  <div class="wrap">
    <nav class="crumb" aria-label="위치"><a href="../">홈</a><span aria-hidden="true">/</span><span>조달 등록 제품</span></nav>
    <h1>조달 등록 제품 통합 목록 — 115품목</h1>
    <p class="sub">HK Audio 42 · 삼아씨디에스 AudioGrid 30 · LED 안내전광판 6 · 유한해은 37. 모든 행의 단가·식별번호는 2026-12-16 나라장터 종합쇼핑몰 조회 기준입니다.</p>
  </div>
</section>

<section class="sec" style="padding-top:34px">
  <div class="wrap">
    <div class="search-panel">
      <div class="search-row">
        <div class="search-field">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
          <input id="productSearch" type="search" placeholder="모델명 · 식별번호 · 브랜드 검색" aria-label="조달 등록 제품 검색" autocomplete="off">
        </div>
      </div>
      <div class="chips" role="group" aria-label="브랜드 필터">
        <span>브랜드</span>
        <button type="button" data-brand-filter="all" aria-pressed="true" class="is-on">전체 115</button>
        <button type="button" data-brand-filter="hk-audio" aria-pressed="false">HK Audio 42</button>
        <button type="button" data-brand-filter="audiogrid" aria-pressed="false">AudioGrid 30</button>
        <button type="button" data-brand-filter="led" aria-pressed="false">LED 안내전광판 6</button>
        <button type="button" data-brand-filter="haeun" aria-pressed="false">해은 37</button>
      </div>
      <div class="filter-grid" style="margin-top:14px">
        <div class="field"><label for="filterCat">분류</label><select id="filterCat"><option value="all">전체 분류</option></select></div>
        <div class="field"><label for="filterPrice">가격대</label>
          <select id="filterPrice">
            <option value="all">전체 가격대</option>
            <option value="lt50">50만 원 미만</option>
            <option value="50-200">50만 ~ 200만 원 미만</option>
            <option value="200-500">200만 ~ 500만 원 미만</option>
            <option value="gte500">500만 원 이상</option>
          </select>
        </div>
        <div class="field"><label>&nbsp;</label><div class="small muted" id="productCount" role="status" aria-live="polite" style="padding-top:10px">불러오는 중…</div></div>
      </div>
      <p class="small muted" style="margin:12px 0 0"><span class="price-note-on">표시 단가는 2026-12-16 나라장터 종합쇼핑몰 표시 단가이며 계약 갱신·단가 조정으로 달라질 수 있습니다.</span><span class="price-note-off">현재 단가 표시는 비공개로 설정되어 있으며, 견적 요청 시 최신 단가를 안내드립니다.</span> 부가세 포함 여부는 견적서에 명기해 안내드립니다.</p>
    </div>

    <div id="productList" style="margin-top:30px;display:flex;flex-direction:column;gap:36px">
      <p class="muted">품목 데이터를 불러오는 중입니다…</p>
    </div>
    <div id="productEmpty" hidden>
      <div class="notice"><b>조건에 맞는 품목이 없습니다.</b> 검색어나 필터를 바꿔보시거나 이메일(ainsonicav@gmail.com)로 문의해 주세요.</div>
    </div>
    <noscript><div class="notice" style="margin-top:20px"><b>이 목록은 JavaScript로 표시됩니다.</b> 브라우저에서 JavaScript를 켜주시거나, 각 브랜드 페이지(/products/hk-audio/, /products/audiogrid/, /products/haeun/)를 확인해 주세요. 또는 이메일 ainsonicav@gmail.com 으로 문의해 주세요.</div></noscript>

    <div class="notice" style="margin-top:30px">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16.5v.01"/></svg>
      <div><b>계약자 안내</b> — 물품 계약자(제조·공급)는 삼아씨디에스 유한회사와 (유)해은이며, (주)아인소닉은 계약자가 아닌 설치·시공·사후관리 업체입니다. 이 사이트는 조달청·나라장터의 공식 사이트가 아닙니다.</div>
    </div>
  </div>
</section>
</main>'''
    return page("조달 등록 제품 통합 목록 115품목 | 아인소닉 조달·공공", desc, path, "../", body, active="products", jsonld=jsonld(ld))


# ---------------------------------------------------------------- 브랜드 공통 조각
def verify_card(items):
    rows = "".join(f'<div><b>{e(k)}</b><span>{v}</span></div>' for k, v in items)
    return f'''<div class="verify">
  <div class="wrap">
    <div class="verify-card">
      <div class="vc-head"><span class="badge badge-teal">조달 확인 카드</span><h2>조달 가능 + 설치 상담 가능 — 첫 화면 요약</h2></div>
      <div class="verify-grid">{rows}</div>
    </div>
  </div>
</div>'''


def model_cards(cards, base):
    out = ['<div class="models-grid">']
    for c in cards:
        q = base + "quote/?item=" + c["model"].replace(" ", "%20") + "&id=" + c["id"] + "&brand=" + c["brand"]
        out.append(f'''<article class="mcard">
  <div class="cat">{e(c['cat'])}</div>
  <div class="model">{e(c['model'])}</div>
  <div class="spec">{e(c['spec'])}</div>
  <div class="price">{price(c['price'], c['brand'])}</div>
  <div class="ids">식별번호 {e(c['id'])}</div>
  <div class="actions"><a class="btn btn-main btn-sm btn-block" href="{q}">견적 요청</a></div>
</article>''')
    out.append('</div>')
    return "\n".join(out)


def table_shell(caption, tbody_attr):
    return f'''<div class="table-wrap cards-wrap">
  <table class="tbl cards cards-fancy">
    <caption>{caption}</caption>
    <thead><tr>
      <th scope="col">분류</th><th scope="col">모델명</th><th scope="col">조달 등록 품명</th><th scope="col">식별번호</th>
      <th scope="col" class="num">단가(원)</th><th scope="col">조달 구분 · 계약종료</th><th scope="col">비고</th><th scope="col">견적</th>
    </tr></thead>
    <tbody {tbody_attr}></tbody>
  </table>
</div>'''


def who_section():
    return '''<section class="sec alt">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">WHAT AINSONIC DOES</p>
      <h2>아인소닉이 하는 일 — 설치·시공 파트너</h2>
    </div>
    <div class="prose">
      <p>아인소닉은 현장 실사, 배선·랙 정리, 스피커 위치·지향 설정, 레벨·음색 튜닝, 시운전, 사용자 교육, 설치 후 점검까지 맡습니다. 전북 지역 현장에서 (유)해은과 시공 협력 경험이 있으며, 수도권·경기 현장의 설치·시공 상담을 아인소닉이 맡습니다.</p>
      <p>물품 계약은 조달 등록 계약자(삼아씨디에스 유한회사·(유)해은)와, 설치·시공은 아인소닉과 진행하시면 됩니다. (주)아인소닉은 나라장터 종합쇼핑몰 계약자가 아닙니다.</p>
    </div>
    <ul class="steps-list" style="margin-top:18px">
      <li>현장 실사 · 도면·배선 검토</li>
      <li>배선 · 랙 정리</li>
      <li>스피커 위치·지향 설정</li>
      <li>레벨 · 음색 튜닝</li>
      <li>시운전 · 사용자 교육</li>
      <li>설치 후 점검 안내</li>
    </ul>
  </div>
</section>'''


# ---------------------------------------------------------------- HK Audio 페이지
def build_hk():
    path = "products/hk-audio/"
    desc = ("삼아사운드 HK Audio 조달 등록 모델 42품목(스피커 20·브래킷 22). 계약자 삼아씨디에스 유한회사, "
            "다수공급자계약(MAS), 계약종료 2027.09.30, 인도조건 현장설치도, 2026-12-16 나라장터 종합쇼핑몰 조회 기준.")
    faq = [
        ("이 페이지의 품목은 조달 등록 제품인가요?",
         "HK Audio 스피커 20종·브래킷 22종은 2026-12-16 나라장터 종합쇼핑몰 기준 다수공급자계약(MAS)으로 등록되어 있습니다. 계약자는 삼아씨디에스 유한회사이고, (주)아인소닉은 계약자가 아닌 설치·시공·사후관리 상담 업체입니다."),
        ("앰프도 조달 등록 품목으로 함께 구매할 수 있나요?",
         "이 페이지의 HK Audio 스피커는 저임피던스 방식으로, 조달 등록 115품목 안에 대응 앰프는 없습니다. 앰프는 별도 견적으로 안내드립니다. AudioGrid의 앰프 9종은 100V 라인 방식이라 대체 품목이 아닙니다."),
        ("브래킷은 어떤 스피커에 맞나요?",
         "U Bracket VR 6종은 품명에 적힌 VR2 모델과 1:1로 대응합니다. WALL PLATE·Speaker Tilt Angle은 VORTIS 전 모델, Cluster Plate·확장 플레이트는 VR2-10810 전용과 그 외 VORTIS 모델용으로 나뉩니다. CX 8은 TB-X8, CX 12·15는 TB-XNQ, COSMO C 6·C 8·C 10은 C-GSA·CRF 프레임이 대응합니다. 표의 ‘대응’ 항목을 확인해 주세요."),
    ]
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "아인소닉 조달·공공", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "조달 등록 제품", "item": SITE + "products/"},
                {"@type": "ListItem", "position": 3, "name": "HK Audio", "item": SITE + path},
            ]},
            {"@type": "Service", "name": "HK Audio 조달 등록 모델 설치·시공 상담", "provider": {"@id": "https://www.ainsonic.com/#business"}, "areaServed": "대한민국", "url": SITE + path},
            faq_ld(faq, path),
        ],
    }
    verify = verify_card([
        ("등록처", "나라장터 종합쇼핑몰"),
        ("조달 구분", "다수공급자계약(MAS)"),
        ("품목 수", "42품목<small>스피커 20 · 브래킷 22</small>"),
        ("계약종료", "2027.09.30"),
        ("인도조건", "현장설치도<small>납품기한 60일 · 공급가능지역 전지역</small>"),
        ("계약자 (제조·공급)", "삼아씨디에스 유한회사<small>사업자등록번호 775-81-00985 · 원산지 독일</small>"),
        ("설치·세팅·시운전·사후관리", "(주)아인소닉<small>계약자가 아닌 설치·시공 상담 업체</small>"),
        ("조회일", "2026-12-16<small>나라장터 종합쇼핑몰 공개 정보</small>"),
    ])
    cards = [
        {"cat": "스피커 · VR2 계열", "model": "VR2-10810", "spec": "100W · VR2 계열 · U브래킷 VR 10810 대응", "price": "3,440,000원", "id": "25696814", "brand": "hk-audio"},
        {"cat": "스피커 · VR2 계열", "model": "VR2-11210", "spec": "350W · VR2 계열 · U브래킷 VR 11210 대응", "price": "4,900,000원", "id": "25696816", "brand": "hk-audio"},
        {"cat": "스피커 · CONTOUR X", "model": "CX 12 L", "spec": "500W · CX 12 좌측(L) · 좌우 페어 구성", "price": "8,230,000원", "id": "26124144", "brand": "hk-audio"},
        {"cat": "스피커 · COSMO C", "model": "C 10", "spec": "800W · C 계열 · 등록 스피커 20종 중 가장 높은 등록 단가", "price": "15,030,000원", "id": "25696811", "brand": "hk-audio"},
        {"cat": "스피커 · CS 서브우퍼", "model": "CS 218", "spec": "3200W · 등록 스피커 20종 중 최대 출력", "price": "14,750,000원", "id": "25696809", "brand": "hk-audio"},
    ]
    body = f'''<main id="main">
<section class="page-head">
  <div class="wrap">
    <nav class="crumb" aria-label="위치"><a href="../../">홈</a><span aria-hidden="true">/</span><a href="../">조달 등록 제품</a><span aria-hidden="true">/</span><span>HK Audio</span></nav>
    <h1>삼아사운드 HK Audio — 조달 등록 42품목</h1>
    <p class="sub">스피커 20품목 · 브래킷 22품목. 나라장터 종합쇼핑몰 다수공급자계약(MAS) 등록 모델입니다.</p>
    <span class="who">계약자(제조·공급): 삼아씨디에스 유한회사 · 설치·시공·사후관리 상담: (주)아인소닉</span>
  </div>
</section>

{verify}

<section class="sec" style="padding-top:52px">
  <div class="wrap">
    <div class="tip">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
      <div><b>조달 검색 팁 — 종합쇼핑몰에서 ‘Hk audio’ 또는 ‘삼아씨디에스’로 검색</b>
      등록 품명이 ‘스피커, Hk audio, (DE)VR2-10810, 100W’ 형태입니다. 품목 식별번호(예: VR2-10810 = 25696814)로 찾아도 됩니다. <a href="../../quote/?brand=hk-audio">HK Audio 견적 요청 →</a></div>
    </div>

    <div class="sec-head" style="margin-top:40px">
      <p class="eyebrow">REPRESENTATIVE MODELS</p>
      <h2>대표 모델 5선</h2>
      <p>규격과 단가는 2026-12-16 나라장터 종합쇼핑몰 표시값 기준입니다. 제품 사진은 제조사 사용 허락 후 교체 예정이며, 현재는 규격 카드로 안내합니다.</p>
    </div>
    {model_cards(cards, "../../")}

    <div class="sec-head" style="margin-top:48px">
      <p class="eyebrow">SYSTEM CONCEPT</p>
      <h2>무엇에 쓰는 제품군인가 — 구성 개념</h2>
    </div>
    <div class="diagram" style="max-width:840px">{svg_hk_block()}</div>
    <p class="small muted" style="max-width:840px">HK Audio 공개 브로셔·레퍼런스의 구성을 요약해 아인소닉이 직접 그린 개념도입니다. 실제 구성은 현장 실사 후 확정합니다. 모바일에서는 블록도를 좌우로 밀어서 볼 수 있습니다.</p>

    <div class="sec-head" style="margin-top:48px">
      <p class="eyebrow">ALL ITEMS · 42</p>
      <h2>전체 품목 표 — 스피커 20 · 브래킷 22</h2>
      <p>스피커 20품목을 먼저 펼쳐 두었습니다. 브래킷 22품목은 아래 접힌 항목에서 확인하세요.</p>
    </div>
    {table_shell("<span class='price-note-on'>조달 등록 정보 2026-12-16 나라장터 종합쇼핑몰 조회 기준</span><span class='price-note-off'>조달 등록 정보 2026-12-16 조회 기준 · 단가 비공개 설정</span>", 'data-fill="hk-audio|main|스피커"')}
    <p class="tbl-foot">{PRICE_NOTE}</p>

    <details class="fold">
      <summary>전용 브래킷 22품목 (부속) <small>U Bracket · Cluster Plate · WALL PLATE · CRF 프레임 등</small></summary>
      <div class="fold-body">
        {table_shell("브래킷 22품목 — 대응 스피커 표시 포함", 'data-fill="hk-audio|main|브래킷"')}
        <p class="tbl-foot">{PRICE_NOTE}</p>
      </div>
    </details>

    <details class="fold">
      <summary>브래킷 ↔ 스피커 대응표 <small>제조사 제품 페이지 기준</small></summary>
      <div class="fold-body">
        <div class="table-wrap"><table class="tbl tbl-compact" style="min-width:640px">
          <thead><tr><th scope="col">브래킷</th><th scope="col">대응 스피커</th><th scope="col">비고</th></tr></thead>
          <tbody>
            <tr><td>U Bracket VR 10810 / 11210 / 11510 / 11214 / 11514 / 21214</td><td>VR2-10810 / 11210 / 11510 / 11214 / 11514 / 21214</td><td>모델별 1:1 대응</td></tr>
            <tr><td>WALL PLATE · Speaker Tilt Angle</td><td>VORTIS 전 모델</td><td>벽면·천장 / 5° 단위, 최대 45° 틸트</td></tr>
            <tr><td>Cluster plate 0°/10° VR(2)-10810 + 확장 플레이트 0°/10°</td><td>VR2-10810 클러스터 전용</td><td>3통 이상 클러스터에 확장 플레이트</td></tr>
            <tr><td>Cluster plate 0°/10° VORTIS (2) + 확장 플레이트</td><td>VR 10810을 제외한 VORTIS 전 모델</td><td>3통 이상 클러스터에 확장 플레이트</td></tr>
            <tr><td>TB-X8</td><td>CX 8</td><td>L 브래킷 · 측면 M8 2볼트 · 틸트 조정</td></tr>
            <tr><td>TB-XNQ</td><td>CX 12 · CX 15</td><td>틸트 브래킷(트러스·천장·월브래킷·삼각대)</td></tr>
            <tr><td>C-GSA</td><td>COSMO C 6 · C 8 · C 10</td><td>그라운드스택 어댑터(9단계 각도)</td></tr>
            <tr><td>CRF-PB</td><td>COSMO C 6 · C 8 · C 10</td><td>풀백(각도) 프레임</td></tr>
            <tr><td>CRF-60</td><td>COSMO C 6 · C 8 · C 10</td><td>플라이 프레임(소형 어레이, MWL 350kg)</td></tr>
            <tr><td>CRF-80</td><td>COSMO C 6 · C 8 · C 10 · CF 118</td><td>플라이 프레임(대형 어레이, MWL 700kg)</td></tr>
          </tbody>
        </table></div>
      </div>
    </details>
  </div>
</section>

{who_section()}

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><p class="eyebrow">FAQ</p><h2>HK Audio 자주 묻는 질문</h2></div>
    {faq_html(faq)}
    <div class="cta-band" style="margin-top:34px">
      <div><h2>HK Audio 42품목 중 필요한 모델을 알려주세요</h2><p>모델명·수량·설치 장소를 보내주시면 조달 등록 단가 기준으로 견적서를 작성해 회신드립니다.</p></div>
      <div class="actions"><a class="btn btn-main" href="../../quote/?brand=hk-audio">HK Audio 견적 요청 →</a><a class="btn btn-ghost" href="../">전체 115품목 보기</a></div>
    </div>
  </div>
</section>
</main>'''
    return page("HK Audio 조달 등록 42품목 — 삼아씨디에스 | 아인소닉 조달·공공", desc, path, "../../", body, active="products", jsonld=jsonld(ld))


# ---------------------------------------------------------------- AudioGrid 페이지
def build_audiogrid():
    path = "products/audiogrid/"
    desc = ("삼아씨디에스 AudioGrid 전관방송 조달 등록 30품목과 LED 안내전광판 6품목. 다수공급자계약(MAS), "
            "계약종료 2027.09.30(LED 2029.02.28), 조회일 2026-12-16. 쇼핑몰에서는 ‘오디오그리드’가 아니라 ‘삼아씨디에스’로 검색합니다.")
    faq = [
        ("왜 ‘오디오그리드’로 검색하면 나오지 않나요?",
         "나라장터 종합쇼핑몰 등록 품명의 브랜드 자리가 계약자명 ‘삼아씨디에스’로 등록되어 있어 ‘삼아씨디에스’로만 검색됩니다. 이 사이트의 식별번호(예: S1608 = 25003193)를 알려 주셔도 됩니다."),
        ("전관방송인데 세부품명이 왜 여러 개인가요?",
         "AudioGrid 30품목은 구내방송장치 하나의 세부품명이 아니라 비상유닛 15 · 오디오앰프 9 · 오디오믹서 2 · 매트릭스로직유닛 1 · 리모트앰프 1 · 전원공급장치 1 · 냉각팬 1로 나뉘어 등록되어 있습니다. 표의 분류를 확인해 주세요."),
        ("LED 안내전광판도 설치까지 맡을 수 있나요?",
         "LED 안내전광판 6품목은 인도조건이 ‘납품장소 하차도’로 현장설치도 품목과 다릅니다. 설치·시공 가능 범위는 계약 조건 확인 후 안내드립니다. 모델과 수량을 알려주시면 확인해 회신드립니다."),
    ]
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "아인소닉 조달·공공", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "조달 등록 제품", "item": SITE + "products/"},
                {"@type": "ListItem", "position": 3, "name": "AudioGrid 전관방송", "item": SITE + path},
            ]},
            {"@type": "Service", "name": "삼아씨디에스 AudioGrid 전관방송 설치·시공 상담", "provider": {"@id": "https://www.ainsonic.com/#business"}, "areaServed": "대한민국", "url": SITE + path},
            faq_ld(faq, path),
        ],
    }
    verify = verify_card([
        ("등록처", "나라장터 종합쇼핑몰"),
        ("조달 구분", "다수공급자계약(MAS)"),
        ("품목 수", "전관방송 30품목<small>+ LED 안내전광판 6품목 (별도 탭)</small>"),
        ("계약종료", "2027.09.30<small>LED 안내전광판 2029.02.28</small>"),
        ("인도조건", "현장설치도<small>LED는 납품장소 하차도 · 납품기한 60일(전광판 30일)</small>"),
        ("계약자 (제조·공급)", "삼아씨디에스 유한회사<small>사업자등록번호 775-81-00985 · 원산지 대한민국</small>"),
        ("설치·세팅·시운전·사후관리", "(주)아인소닉<small>계약자가 아닌 설치·시공 상담 업체 · LED 설치 조건 확인 중</small>"),
        ("조회일", "2026-12-16<small>나라장터 종합쇼핑몰 공개 정보</small>"),
    ])
    cards_ag = [
        {"cat": "전관방송 주장비", "model": "S1608", "spec": "16채널 메인 컨트롤러 · 방송실 랙 설치", "price": "5,560,000원", "id": "25003193", "brand": "audiogrid"},
        {"cat": "전관방송 주장비", "model": "S0816", "spec": "스피커 매트릭스·라인체커(16) · 랙 설치", "price": "2,892,000원", "id": "25007460", "brand": "audiogrid"},
        {"cat": "전관방송 앰프", "model": "S1400", "spec": "1400W · 4ch × 350W · 100V 라인", "price": "5,650,000원", "id": "25130302", "brand": "audiogrid"},
        {"cat": "전관방송 주장비", "model": "T15", "spec": "리모트 마이크(DATA방식)", "price": "2,495,000원", "id": "25156727", "brand": "audiogrid"},
        {"cat": "전관방송 주장비", "model": "S48", "spec": "전용 소프트웨어(기본) · TTS 버전은 S48_TTS", "price": "898,000원", "id": "25032303", "brand": "audiogrid"},
    ]
    cards_led = [
        {"cat": "LED 안내전광판 · COB", "model": "SMAX-I6033-C15", "spec": "COB 1.5625mm · 600×337.5×29.8mm", "price": "2,157,000원", "id": "26048514", "brand": "audiogrid"},
        {"cat": "LED 안내전광판 · GOB", "model": "SMBF-I6033-G25", "spec": "GOB 2.5mm · 600×337.5×31mm", "price": "1,183,000원", "id": "26048497", "brand": "audiogrid"},
    ]
    body = f'''<main id="main">
<section class="page-head">
  <div class="wrap">
    <nav class="crumb" aria-label="위치"><a href="../../">홈</a><span aria-hidden="true">/</span><a href="../">조달 등록 제품</a><span aria-hidden="true">/</span><span>AudioGrid 전관방송</span></nav>
    <h1>삼아씨디에스 AudioGrid 전관방송 — 조달 등록 30품목</h1>
    <p class="sub">AudioGrid(조달 등록명: 삼아씨디에스) 전관방송 시스템 30품목과 같은 계약자(삼아씨디에스 유한회사)의 LED 안내전광판 6품목을 정리했습니다. LED 6품목은 아래 두 번째 탭에서 보실 수 있습니다.</p>
    <span class="who">계약자(제조·공급): 삼아씨디에스 유한회사 · 설치·시공·사후관리 상담: (주)아인소닉</span>
  </div>
</section>

{verify}

<section class="sec" style="padding-top:52px">
  <div class="wrap">
    <div class="tip">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
      <div><b>조달 검색 팁 — ‘오디오그리드’가 아니라 ‘삼아씨디에스’로 검색하세요</b>
      종합쇼핑몰에서 ‘오디오그리드’ 검색은 0건입니다. 등록 품명의 브랜드 자리가 계약자명이라 ‘삼아씨디에스’로만 검색됩니다. 품목 식별번호(예: S1608 = 25003193)를 알려 주셔도 됩니다. <a href="../../quote/?brand=audiogrid">AudioGrid 견적 요청 →</a></div>
    </div>

    <div class="sec-head" style="margin-top:40px">
      <p class="eyebrow">PRODUCT LINE</p>
      <h2>전체 품목 — 탭으로 보기</h2>
      <p>AudioGrid 전관방송 30품목과 LED 안내전광판 6품목은 같은 계약자(삼아씨디에스 유한회사) 라인이지만 계약종료일·인도조건이 달라 탭을 나눴습니다.</p>
    </div>

    <div data-tabs>
      <div class="tabs" role="tablist" aria-label="삼아씨디에스 조달 등록 제품 구분">
        <button class="tab-btn" role="tab" id="tab-ag" aria-controls="panel-ag" aria-selected="true" type="button">AudioGrid 전관방송 <span class="tab-count">30</span></button>
        <button class="tab-btn" role="tab" id="tab-led" aria-controls="panel-led" aria-selected="false" tabindex="-1" type="button" data-hash="led">LED 안내전광판 <span class="tab-count">6</span></button>
      </div>

      <div role="tabpanel" id="panel-ag" aria-labelledby="tab-ag">
        <div class="sec-head" style="margin-bottom:18px"><h3 style="font-size:21px">대표 모델 5선</h3><p class="small muted" style="margin:0">컨트롤러·매트릭스·앰프·리모트 마이크·소프트웨어를 먼저 소개합니다.</p></div>
        {model_cards(cards_ag, "../../")}
        <div class="sec-head" style="margin-top:40px"><p class="eyebrow">SYSTEM BLOCK DIAGRAM</p><h3 style="font-size:21px">AudioGrid 시스템 블록도</h3></div>
        <div class="diagram" style="max-width:900px">{svg_audiogrid_block()}</div>
        <p class="small muted" style="max-width:900px">삼아씨디에스 공개 카달로그 구성을 요약해 아인소닉이 직접 그린 개념도입니다. 모바일에서는 블록도를 좌우로 밀어서 볼 수 있습니다.</p>
        <div class="tbl-tools" style="margin-top:34px"><div><h3 style="margin:0">AudioGrid 전관방송 30품목</h3><div class="small muted">주장비 7 · 앰프 9 · 옵션모듈 13</div></div></div>
        {table_shell("<span class='price-note-on'>조달 등록 정보 2026-12-16 나라장터 종합쇼핑몰 조회 기준</span><span class='price-note-off'>조달 등록 정보 2026-12-16 조회 기준 · 단가 비공개 설정</span>", 'data-fill="audiogrid|main|"')}
        <p class="tbl-foot">{PRICE_NOTE}</p>
      </div>

      <div role="tabpanel" id="panel-led" aria-labelledby="tab-led" hidden>
        <div id="led" style="scroll-margin-top:90px"></div>
        <div class="sec-head" style="margin-bottom:18px"><h3 style="font-size:21px">LED 안내전광판 — 대표 모델</h3><p class="small muted" style="margin:0">600×337.5mm 모듈 · GOB/COB · 납품장소 하차도 · 6품목 모두 [중소기업자간경쟁제품] 표시.</p></div>
        {model_cards(cards_led, "../../")}
        <p class="note small muted" style="margin-top:12px">LED 6품목은 인도조건이 ‘납품장소 하차도’이고 납품기한 30일입니다. 설치·시공 가능 범위는 계약 조건 확인 후 안내드립니다.</p>
        <div class="tbl-tools" style="margin-top:34px"><div><h3 style="margin:0">LED 안내전광판 6품목</h3><div class="small muted">계약종료 2029.02.28 · 세부품명 안내전광판(5512190301)</div></div></div>
        {table_shell("<span class='price-note-on'>조달 등록 정보 2026-12-16 나라장터 종합쇼핑몰 조회 기준</span><span class='price-note-off'>조달 등록 정보 2026-12-16 조회 기준 · 단가 비공개 설정</span>", 'data-fill="audiogrid|led|"')}
        <p class="tbl-foot">{PRICE_NOTE}</p>
      </div>
    </div>
  </div>
</section>

{who_section()}

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><p class="eyebrow">FAQ</p><h2>AudioGrid 자주 묻는 질문</h2></div>
    {faq_html(faq)}
    <div class="cta-band" style="margin-top:34px">
      <div><h2>필요한 모델·수량을 알려주세요</h2><p>줄(존) 구성과 설치 장소를 보내주시면 조달 등록 단가 기준으로 견적서를 작성해 회신드립니다.</p></div>
      <div class="actions"><a class="btn btn-main" href="../../quote/?brand=audiogrid">AudioGrid 견적 요청 →</a><a class="btn btn-ghost" href="../">전체 115품목 보기</a></div>
    </div>
  </div>
</section>
</main>'''
    return page("삼아씨디에스 AudioGrid 전관방송 조달 30품목 + LED 6 | 아인소닉 조달·공공", desc, path, "../../", body, active="products", jsonld=jsonld(ld))


# ---------------------------------------------------------------- 해은 페이지
def build_haeun():
    path = "products/haeun/"
    desc = ("유한해은(예산 맞춤 대안) 조달 등록 37품목 — 스피커 26·오디오앰프 6·오디오믹서 2·이퀄라이저 2·마이크로폰 1. "
            "제3자단가계약(다수공급자계약)·우선(의무)구매대상, 2026-12-16 나라장터 종합쇼핑몰 조회 기준.")
    faq = [
        ("유한해은 라인은 어떤 현장에 맞나요?",
         "예산이 먼저 정해진 현장을 위한 예산 맞춤 대안입니다. 스피커 26종이 낮은 가격대부터 폭넓은 구간을 덮고, 앰프·믹서·이퀄라이저·마이크까지 37품목이 모두 제3자단가계약(다수공급자계약)으로 등록되어 있습니다. 품목·수량을 알려주시면 예산에 맞춰 안내드립니다."),
        ("우선(의무)구매대상은 무엇인가요?",
         "나라장터 종합쇼핑몰 화면에 37건 모두 우선(의무)구매대상(소상공인·창업기업제품·여성기업제품)으로 표시된 품목이라는 뜻입니다. 실제 적용 여부와 절차는 발주기관의 구매 절차를 확인해 주세요."),
        ("종합쇼핑몰에서 어떻게 검색하나요?",
         "등록 품명이 ‘스피커, 해은, Hertz1P, 35W’ 형태여서 종합쇼핑몰에서 ‘해은’으로 검색됩니다. 품목 식별번호(예: Hertz1P = 25923605)를 알려 주셔도 됩니다."),
    ]
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "아인소닉 조달·공공", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "조달 등록 제품", "item": SITE + "products/"},
                {"@type": "ListItem", "position": 3, "name": "유한해은 (예산 맞춤 대안)", "item": SITE + path},
            ]},
            {"@type": "Service", "name": "유한해은 조달 등록 품목 설치·시공 상담", "provider": {"@id": "https://www.ainsonic.com/#business"}, "areaServed": "대한민국", "url": SITE + path},
            faq_ld(faq, path),
        ],
    }
    verify = verify_card([
        ("등록처", "나라장터 종합쇼핑몰"),
        ("조달 구분", "제3자단가계약(다수공급자계약)<small>37건 모두 우선(의무)구매대상 표시</small>"),
        ("품목 수", "37품목<small>스피커 26 · 앰프 6 · 믹서 2 · 이퀄라이저 2 · 마이크 1</small>"),
        ("계약종료", "2027.09.30<small>계약번호 0024C0896 · 계약기간 2024.09.02~2027.09.30</small>"),
        ("인도조건", "현장설치도<small>마이크로폰 YM-01만 납품장소 하차도 · 납품기한 60일</small>"),
        ("계약자 (제조·공급)", "(유)해은<small>사업자등록번호 368-81-02825 · 원산지 대한민국</small>"),
        ("설치·세팅·시운전·사후관리", "(주)아인소닉<small>계약자가 아닌 설치·시공 상담 업체</small>"),
        ("조회일", "2026-12-16<small>나라장터 종합쇼핑몰 공개 정보</small>"),
    ])
    table_a = '''
<div class="table-wrap cards-wrap"><table class="tbl tbl-compact cards">
  <caption>표 A. 제품군 요약 (본문)</caption>
  <thead><tr><th scope="col">제품군</th><th scope="col">대표 모델</th><th scope="col" class="num">품목 수</th><th scope="col">등록 단가 범위(원)</th><th scope="col">규격 한눈에</th></tr></thead>
  <tbody>
    <tr><td data-label="제품군"><b>스피커</b> (HERTZ)</td><td data-label="대표 모델">Hertz1P · Hertz1 · Hertz8P · Hertz-118SF</td><td data-label="품목 수" class="num">26</td><td data-label="등록 단가 범위(원)" class="price">''' + price('300,000 ~ 5,200,000', 'haeun') + '''</td><td data-label="규격 한눈에">35W ~ 800W · Hertz1~15 · line · 115 · 118S 계열</td></tr>
    <tr><td data-label="제품군"><b>오디오앰프</b> (Amplisys)</td><td data-label="대표 모델">Amplisys-600P · Amplisys-800 · Amplisys-1000</td><td data-label="품목 수" class="num">6</td><td data-label="등록 단가 범위(원)" class="price">''' + price('2,200,000 ~ 3,500,000', 'haeun') + '''</td><td data-label="규격 한눈에">2×580W ~ 2×1000W · P형 3종·기본형 3종</td></tr>
    <tr><td data-label="제품군"><b>오디오믹서</b> (Audio-Hertz)</td><td data-label="대표 모델">Audio-Hertz17P · Audio-Hertz17</td><td data-label="품목 수" class="num">2</td><td data-label="등록 단가 범위(원)" class="price">''' + price('2,200,000 ~ 3,500,000', 'haeun') + '''</td><td data-label="규격 한눈에">16채널</td></tr>
    <tr><td data-label="제품군"><b>이퀄라이저</b> (DSP-Hertz)</td><td data-label="대표 모델">DSP-Hertz48P · DSP-Hertz48</td><td data-label="품목 수" class="num">2</td><td data-label="등록 단가 범위(원)" class="price">''' + price('2,800,000 ~ 3,500,000', 'haeun') + '''</td><td data-label="규격 한눈에">DSP 7밴드</td></tr>
    <tr><td data-label="제품군"><b>마이크로폰</b> (YM)</td><td data-label="대표 모델">YM-01</td><td data-label="품목 수" class="num">1</td><td data-label="등록 단가 범위(원)" class="price">''' + price('175,000', 'haeun') + '''</td><td data-label="규격 한눈에">80~15000Hz · 인도조건 하차도</td></tr>
    <tr><td data-label="합계" colspan="2"><b>합계</b></td><td data-label="품목 수" class="num"><b>37</b></td><td data-label="등록 단가 범위(원)" class="price">''' + price('175,000 ~ 5,200,000', 'haeun') + '''</td><td data-label="규격 한눈에">37건 모두 제3자단가계약(다수공급자계약) · 우선(의무)구매대상</td></tr>
  </tbody>
</table></div>'''
    table_b_rows = [
        ("Hertz1P", "스피커", "스피커, 해은, Hertz1P, 35W", "25923605", "300,000", "제3자단가(MAS)", "2027.09.30", "25923605"),
        ("Hertz10", "스피커", "스피커, 해은, Hertz10, 250W", "25916395", "2,200,000", "제3자단가(MAS)", "2027.09.30", "25916395"),
        ("Hertz15FP", "스피커", "스피커, 해은, Hertz15FP, 480W", "25923611", "2,500,000", "제3자단가(MAS)", "2027.09.30", "25923611"),
        ("Hertz-line5W", "스피커", "스피커, 해은, Hertz-line5W, 600W", "25923617", "5,200,000", "제3자단가(MAS)", "2027.09.30", "25923617"),
        ("Amplisys-600P", "오디오앰프", "오디오앰프, 해은, Amplisys-600P, 2×580W", "25923622", "2,200,000", "제3자단가(MAS)", "2027.09.30", "25923622"),
        ("Amplisys-1000", "오디오앰프", "오디오앰프, 해은, Amplisys-1000, 2×1000W", "25916391", "3,500,000", "제3자단가(MAS)", "2027.09.30", "25916391"),
        ("Audio-Hertz17", "오디오믹서", "오디오믹서, 해은, Audio-Hertz17, 16ch", "25921695", "3,500,000", "제3자단가(MAS)", "2027.09.30", "25921695"),
        ("YM-01", "마이크로폰", "마이크로폰, 해은, YM-01, 80~15000Hz", "25607410", "175,000", "제3자단가(MAS)", "2027.09.30", "25607410"),
    ]
    rows_b = ""
    for m, cat, reg, pid, pr, ct, ce, _ in table_b_rows:
        q = f'../../quote/?item={m.replace(" ", "%20")}&id={pid}&brand=haeun'
        rows_b += (f'<tr><td data-label="모델명" class="model">{e(m)}</td><td data-label="분류">{e(cat)}</td><td data-label="조달 등록 품명" class="reg">{e(reg)}</td><td data-label="식별번호" class="id">{e(pid)}</td>'
                   f'<td data-label="조달 단가(원)" class="num price">{price(pr, "haeun")}</td><td data-label="조달 구분">{e(ct)}</td><td data-label="계약종료" class="mono">{e(ce)}</td>'
                   f'<td data-label="견적" class="q"><a class="btn btn-main btn-sm" href="{q}">견적</a></td></tr>')
    table_b = f'''
<div class="table-wrap cards-wrap"><table class="tbl cards">
  <caption>표 B. 대표 모델 8선 — 가격대 이해용</caption>
  <thead><tr><th scope="col">모델명</th><th scope="col">분류</th><th scope="col">조달 등록 품명</th><th scope="col">식별번호</th><th scope="col" class="num">조달 단가(원)</th><th scope="col">조달 구분</th><th scope="col">계약종료</th><th scope="col">견적</th></tr></thead>
  <tbody>{rows_b}</tbody>
</table></div>'''
    body = f'''<main id="main">
<section class="page-head">
  <div class="wrap">
    <nav class="crumb" aria-label="위치"><a href="../../">홈</a><span aria-hidden="true">/</span><a href="../">조달 등록 제품</a><span aria-hidden="true">/</span><span>유한해은</span></nav>
    <h1>유한해은 — 예산 맞춤 대안, 조달 등록 37품목</h1>
    <p class="sub">예산 구간에 맞춰 고를 수 있는 가격대와 조건을 정리한 라인입니다. 스피커(HERTZ)·앰프(Amplisys)·믹서·이퀄라이저·마이크 37품목.</p>
    <span class="who">계약자(제조·공급): (유)해은 · 설치·시공·사후관리 상담: (주)아인소닉</span>
  </div>
</section>

{verify}

<section class="sec" style="padding-top:52px">
  <div class="wrap">
    <div class="tip">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
      <div><b>조달 검색 팁 — 종합쇼핑몰에서 ‘해은’으로 검색</b>
      등록 품명이 ‘스피커, 해은, Hertz1P, 35W’ 형태입니다. 37건 모두 우선(의무)구매대상 표시가 있습니다. 품목 식별번호(예: Hertz1P = 25923605)로 찾아도 됩니다. <a href="../../quote/?brand=haeun">해은 견적 요청 →</a></div>
    </div>

    <div class="prose" style="margin-top:28px">
      <p>예산이 먼저 정해진 현장을 위해, 낮은 가격대부터 시작해 폭넓은 예산 구간을 덮는 유한해은((유)해은) 라인을 함께 소개합니다. 스피커(HERTZ)·앰프(Amplisys)·믹서(Audio-Hertz)·이퀄라이저(DSP-Hertz)·마이크(YM) 37개 품목이 나라장터 종합쇼핑몰에 등록(제3자단가계약·우선(의무)구매대상)되어 있으며, 품목명 ‘해은’으로 검색하실 수 있습니다.</p>
    </div>

    <div class="sec-head" style="margin-top:34px">
      <p class="eyebrow">SUMMARY</p>
      <h2>제품군 요약</h2>
      <p>가격대와 규격을 한눈에 보실 수 있도록 제품군별로 묶었습니다.</p>
    </div>
    {table_a}
    <p class="tbl-foot">{PRICE_NOTE}</p>

    <div class="sec-head" style="margin-top:40px">
      <h2>대표 모델 8선</h2>
      <p>가격대를 이해하실 수 있도록 제품군별 대표 모델을 골랐습니다.</p>
    </div>
    {table_b}
    <p class="tbl-foot">{PRICE_NOTE} 부가세 포함 여부·조달수수료는 견적서에 명기해 안내드립니다.</p>

    <details class="fold" id="all">
      <summary>유한해은 37품목 전체 보기 <small>스피커 26 · 앰프 6 · 믹서 2 · 이퀄라이저 2 · 마이크 1</small></summary>
      <div class="fold-body">
        {table_shell("유한해은 37품목 전량 — 2026-12-16 나라장터 종합쇼핑몰 조회 기준", 'data-fill="haeun|budget|"')}
        <p class="tbl-foot">{PRICE_NOTE}</p>
      </div>
    </details>
  </div>
</section>

{who_section()}

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><p class="eyebrow">FAQ</p><h2>유한해은 자주 묻는 질문</h2></div>
    {faq_html(faq)}
    <div class="cta-band" style="margin-top:34px">
      <div><h2>예산과 수량을 알려주시면 맞는 품목을 골라 드립니다</h2><p>설치 장소와 희망 납기를 함께 보내주시면 조달 등록 단가 기준으로 견적서를 작성해 회신드립니다.</p></div>
      <div class="actions"><a class="btn btn-main" href="../../quote/?brand=haeun">해은 견적 요청 →</a><a class="btn btn-ghost" href="../">전체 115품목 보기</a></div>
    </div>
  </div>
</section>
</main>'''
    return page("유한해은 조달 등록 37품목 — 예산 맞춤 대안 | 아인소닉 조달·공공", desc, path, "../../", body, active="products", jsonld=jsonld(ld))


# ---------------------------------------------------------------- 견적 페이지
def build_quote():
    path = "quote/"
    desc = ("아인소닉 조달·공공 견적·견본 요청. 품목을 고르면 브랜드·모델·식별번호·단가·계약자가 자동으로 채워집니다. "
            "견적요청서(과업지시서)를 이메일 ainsonicav@gmail.com 또는 양식으로 보내주세요.")
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "아인소닉 조달·공공", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "견적·견본 요청", "item": SITE + path},
            ]},
        ],
    }
    body = '''<main id="main">
<section class="page-head">
  <div class="wrap">
    <nav class="crumb" aria-label="위치"><a href="../">홈</a><span aria-hidden="true">/</span><span>견적·견본 요청</span></nav>
    <h1>견적·견본 요청</h1>
    <p class="sub">견적요청서(품명·수량·납기·설치 장소)를 이메일이나 아래 견적 요청 양식으로 보내 주시면, 조달 등록 품목은 계약단가 기준으로, 설치·시공은 범위를 나눠 견적서로 회신드립니다. 회신 기한은 접수 시 안내드립니다.</p>
  </div>
</section>

<section class="sec" style="padding-top:34px">
  <div class="wrap">
    <div class="notice notice-info" style="margin-bottom:22px">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16.5v.01"/></svg>
      <div><b>계약 구조 안내</b> — 물품 계약은 계약자(삼아씨디에스 유한회사 / (유)해은)와, 설치·시공은 (주)아인소닉과 진행됩니다. (주)아인소닉은 나라장터 종합쇼핑몰 계약자가 아닙니다. 이 사이트는 조달청·나라장터 공식 사이트가 아닙니다.</div>
    </div>

    <div class="quote-grid">
      <div class="form-card">
        <form id="quoteForm" novalidate>
          <div class="selected-item" aria-live="polite">
            <h3>선택한 조달 품목 <span class="badge badge-teal">자동 채움</span></h3>
            <div class="si-grid">
              <div><b>브랜드</b><span id="siBrand">—</span></div>
              <div><b>모델명</b><span id="siModel">—</span></div>
              <div><b>식별번호</b><span id="siId">—</span></div>
              <div><b>조달 단가</b><span id="siPrice">—</span></div>
              <div><b>조달 구분 · 계약종료</b><span id="siContract">—</span></div>
              <div><b>계약자 (제조·공급)</b><span id="siVendor">—</span></div>
              <div><b>인도조건</b><span id="siIncoterm">—</span></div>
              <div class="si-wide"><b>조달 등록 품명</b><span id="siRegName">—</span></div>
            </div>
            <div class="field" style="margin-top:12px">
              <label for="itemSelect">품목 변경·선택</label>
              <select id="itemSelect"><option value="">— 불러오는 중 —</option></select>
              <small>브랜드 페이지의 [견적 요청] 버튼으로 들어오시면 품목이 자동으로 선택됩니다.</small>
            </div>
          </div>

          <div class="form-grid">
            <div class="field">
              <label for="org">기관·학교명<span class="req" aria-hidden="true">*</span></label>
              <input id="org" name="org" type="text" required placeholder="예: ○○고등학교 / ○○구청">
            </div>
            <div class="field">
              <label for="contact">담당자 (부서·직위·성명)<span class="req" aria-hidden="true">*</span></label>
              <input id="contact" name="contact" type="text" required placeholder="예: 행정실 / 주무관 / 홍길동">
            </div>
            <div class="field">
              <label for="email">연락처·이메일<span class="req" aria-hidden="true">*</span></label>
              <input id="email" name="email" type="text" required placeholder="예: 02-000-0000 / name@school.kr">
            </div>
            <div class="field">
              <label for="noticeNo">사업명·공고번호 <span class="muted small">(선택)</span></label>
              <input id="noticeNo" name="noticeNo" type="text" placeholder="나라장터 공고번호 · 학교장터 요청번호">
            </div>
            <div class="field full">
              <label for="itemQty">품목·수량<span class="req" aria-hidden="true">*</span></label>
              <input id="itemQty" name="itemQty" type="text" required placeholder="예: 삼아씨디에스 S1608 × 1대, S0816 × 1대">
              <small>품목을 선택하시면 모델명이 미리 채워집니다. 뒤에 수량을 적어 주세요.</small>
            </div>
            <div class="field">
              <label for="place">설치(납품) 장소<span class="req" aria-hidden="true">*</span></label>
              <input id="place" name="place" type="text" required placeholder="예: 본관 2층 방송실 / 체육관">
            </div>
            <div class="field">
              <label for="due">희망 납기·견적 회신 기한<span class="req" aria-hidden="true">*</span></label>
              <input id="due" name="due" type="date" required>
            </div>
            <div class="field">
              <label for="reqType">요청 구분<span class="req" aria-hidden="true">*</span></label>
              <select id="reqType" name="reqType" required>
                <option value="견적">견적</option>
                <option value="견본·데모">견본·데모</option>
                <option value="카탈로그·규격서">카탈로그·규격서</option>
                <option value="실적증명서">실적증명서</option>
              </select>
            </div>
            <div class="field">
              <label for="files">첨부 (과업지시서·규격서·견적요청서) <span class="muted small">(선택)</span></label>
              <input id="files" name="files" class="file" type="file" multiple>
              <small>파일은 메일 앱에서 직접 첨부해 주세요.</small>
            </div>
            <div class="field full">
              <label for="memo">추가 요청사항 <span class="muted small">(선택)</span></label>
              <textarea id="memo" name="memo" placeholder="존 구성, 기존 장비 연동, 현장 상황 등"></textarea>
            </div>
            <div class="field full">
              <label class="consent"><input id="consent" name="consent" type="checkbox" required>
                <span>입력하신 정보는 견적·상담 회신 목적으로만 사용하며, <a href="https://www.ainsonic.com/privacy.html" rel="noopener">개인정보처리방침</a>에 따라 처리하는 것에 동의합니다.<span class="req" aria-hidden="true">*</span></span></label>
            </div>
          </div>

          <div class="form-actions">
            <button class="btn btn-main" type="submit">견적 요청 메일 초안 만들기</button>
            <a class="btn btn-outline" href="mailto:ainsonicav@gmail.com">이메일로 바로 보내기</a>
            <span class="small muted">메일 앱에서 내용을 확인한 뒤 보내기를 눌러 주세요.</span>
          </div>
          <div id="quoteStatus" class="form-status" role="status" aria-live="polite" hidden></div>
          <pre id="quoteSummary" class="summary-box" hidden></pre>
          <div class="form-actions" style="margin-top:10px"><button id="copySummary" class="btn btn-outline btn-sm" type="button" hidden>내용 복사</button></div>
        </form>
      </div>

      <aside class="side-card">
        <h3>접수처</h3>
        <div class="contact-line"><span>이메일</span><b><a href="mailto:ainsonicav@gmail.com">ainsonicav@gmail.com</a></b></div>
        <div class="contact-line"><span>전화</span><b><a href="tel:01035996733">010-3599-6733</a></b></div>
        <div class="contact-line"><span>운영</span><b>(주)아인소닉</b></div>
        <h3 style="margin-top:18px">보내주시면 좋은 것</h3>
        <ul>
          <li>품명·모델명·수량</li>
          <li>설치(납품) 장소와 현장 규모</li>
          <li>희망 납기·견적 회신 기한</li>
          <li>과업지시서·규격서·견적요청서(있는 경우)</li>
          <li>요청 구분: 견적 / 견본·데모 / 카탈로그·규격서 / 실적증명서</li>
        </ul>
        <h3>안내</h3>
        <p>견적서에는 사업자등록증과 보유 등록 서류·실적을 요청하신 범위에서 첨부합니다. 회신 기한과 견본·데모 일정은 접수 시 확인해 안내드립니다.</p>
        <p class="small muted" style="margin:0">이 양식은 정적 페이지입니다. 제출 버튼을 누르면 작성 내용이 메일 초안으로 만들어지며, 실제 발송은 보내는 분의 메일 앱에서 이루어집니다.</p>
      </aside>
    </div>
  </div>
</section>
</main>'''
    return page("견적·견본 요청 | 아인소닉 조달·공공", desc, path, "../", body, active="quote", jsonld=jsonld(ld))


# ---------------------------------------------------------------- 404
def build_404():
    body = '''<main id="main">
<div class="center-page">
  <div class="code">404</div>
  <h1>페이지를 찾을 수 없습니다</h1>
  <p class="muted" style="max-width:560px">주소가 바뀌었거나 없는 페이지입니다. 아래에서 조달 등록 제품을 확인해 주세요.</p>
  <div class="hero-cta" style="justify-content:center;display:flex;gap:10px;flex-wrap:wrap">
    <a class="btn btn-main" href="/">홈으로</a>
    <a class="btn btn-outline" href="/products/">조달 등록 제품 115품목</a>
    <a class="btn btn-outline" href="/quote/">견적·견본 요청</a>
  </div>
</div>
</main>'''
    return page("페이지를 찾을 수 없습니다 | 아인소닉 조달·공공", "요청하신 페이지를 찾을 수 없습니다.",
                "404.html", "/", body)


def main():
    files = {
        "index.html": build_index(),
        "products/index.html": build_products_index(),
        "products/hk-audio/index.html": build_hk(),
        "products/audiogrid/index.html": build_audiogrid(),
        "products/haeun/index.html": build_haeun(),
        "quote/index.html": build_quote(),
        "404.html": build_404(),
    }
    for rel, content in files.items():
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        print("wrote", rel, len(content))
    # sitemap
    urls = [
        ("", "1.0"), ("products/", "0.9"), ("products/hk-audio/", "0.9"),
        ("products/audiogrid/", "0.9"), ("products/haeun/", "0.8"), ("quote/", "0.8"),
    ]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, pri in urls:
        sm.append(f'  <url><loc>{SITE}{u}</loc><lastmod>2026-12-16</lastmod><changefreq>weekly</changefreq><priority>{pri}</priority></url>')
    sm.append('</urlset>')
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    print("wrote sitemap.xml")


if __name__ == "__main__":
    main()
