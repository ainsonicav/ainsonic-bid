#!/usr/bin/env python3
"""로컬 정적 서버 + headless Chromium으로 페이지를 열어 스크린샷과 동작 점검 결과를 만든다.
사용: LD_LIBRARY_PATH=... python3 scripts/review_shots.py [outdir]"""
import json
import sys
import threading
import time
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "/workspace/scratch/bid_review")
OUT.mkdir(parents=True, exist_ok=True)
PORT = 8791

handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


handler = partial(Quiet, directory=str(ROOT))
srv = ThreadingHTTPServer(("127.0.0.1", PORT), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{PORT}/"

report = {"console_errors": [], "overflow": {}, "checks": {}, "screens": []}


def overflow_check(page, name, expected=None):
    res = page.evaluate("""(expected) => {
        const vv = window.visualViewport ? window.visualViewport.width : window.innerWidth;
        const vw = Math.min(window.innerWidth, vv, expected || 99999);
        const docOver = document.documentElement.scrollWidth - vw;
        const bad = [];
        document.querySelectorAll('body *').forEach(el => {
            const cs = getComputedStyle(el);
            if (cs.display === 'none' || cs.visibility === 'hidden') return;
            const r = el.getBoundingClientRect();
            if (r.width === 0 || r.height === 0) return;
            if (r.right > vw + 1.5 || r.left < -1.5) {
                if (el.closest('.table-wrap') || el.closest('.summary-box') || el.closest('.diagram')) return;
                if (el.closest('.nav-links') && !el.closest('.nav-links.open')) return;
                bad.push({tag: el.tagName, cls: (el.className && el.className.toString().slice(0, 60)) || '', id: el.id || '',
                          left: Math.round(r.left), right: Math.round(r.right), text: (el.textContent || '').trim().slice(0, 30)});
            }
        });
        return {docOver, innerWidth: window.innerWidth, vv: vv, bad: bad.slice(0, 12)};
    }""", expected)
    report["overflow"][name] = res


def shot(page, name, locator=None, full=False):
    p = OUT / (name + ".png")
    if locator is not None:
        locator.screenshot(path=str(p))
    else:
        page.screenshot(path=str(p), full_page=full)
    report["screens"].append(str(p))


with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--no-sandbox"])
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    errs = []
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda ex: errs.append(str(ex)))

    # ---------- HOME desktop ----------
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_timeout(400)
    shot(page, "home_desktop_hero")
    for sec in ("products", "search", "solutions", "flow", "credentials", "process", "faq", "contact"):
        loc = page.locator("#" + sec)
        try:
            loc.scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            shot(page, f"home_desktop_{sec}", loc)
        except Exception as ex:
            report["checks"].setdefault("shot_errors", []).append(f"home {sec}: {ex}")
    overflow_check(page, "home_1440", 1440)

    # search interactions
    page.fill("#homeSearch", "S1608")
    page.wait_for_timeout(350)
    txt = page.locator("#homeResults").inner_text()
    report["checks"]["home_search_S1608"] = {"meta": page.locator("#homeMeta").inner_text(), "hasS1608": "S1608" in txt, "text": txt[:220]}
    shot(page, "home_desktop_search_S1608", page.locator(".search-panel"))
    page.fill("#homeSearch", "오디오그리드")
    page.wait_for_timeout(350)
    report["checks"]["home_search_audiogrid_alias"] = page.locator("#homeMeta").inner_text()
    page.fill("#homeSearch", "해은")
    page.wait_for_timeout(350)
    report["checks"]["home_search_haeun"] = page.locator("#homeMeta").inner_text()
    page.fill("#homeSearch", "25003193")
    page.wait_for_timeout(350)
    report["checks"]["home_search_id"] = {"meta": page.locator("#homeMeta").inner_text(), "txt": page.locator("#homeResults").inner_text()[:160]}

    # ---------- PRODUCTS desktop ----------
    page.goto(BASE + "products/", wait_until="networkidle")
    page.wait_for_timeout(500)
    report["checks"]["products_count_default"] = page.locator("#productCount").inner_text()
    shot(page, "products_desktop_top")
    shot(page, "products_desktop_list", page.locator("#productList section.list-group").first)
    page.click('[data-brand-filter="haeun"]')
    page.wait_for_timeout(200)
    report["checks"]["products_count_haeun"] = page.locator("#productCount").inner_text()
    page.click('[data-brand-filter="led"]')
    page.wait_for_timeout(200)
    report["checks"]["products_count_led"] = page.locator("#productCount").inner_text()
    page.click('[data-brand-filter="all"]')
    page.fill("#productSearch", "S1608")
    page.wait_for_timeout(350)
    report["checks"]["products_search_S1608"] = page.locator("#productCount").inner_text()
    page.fill("#productSearch", "")
    page.select_option("#filterPrice", "lt50")
    page.wait_for_timeout(250)
    report["checks"]["products_price_lt50"] = page.locator("#productCount").inner_text()
    shot(page, "products_desktop_filter", page.locator(".search-panel"))
    overflow_check(page, "products_1440", 1440)

    # ---------- HK desktop ----------
    page.goto(BASE + "products/hk-audio/", wait_until="networkidle")
    page.wait_for_timeout(450)
    report["checks"]["hk_rows"] = {
        "speakers": page.locator('tbody[data-fill="hk-audio|main|스피커"] tr').count(),
        "brackets": page.locator('tbody[data-fill="hk-audio|main|브래킷"] tr').count(),
    }
    shot(page, "hk_desktop_top")
    shot(page, "hk_desktop_models", page.locator(".models-grid"))
    shot(page, "hk_desktop_diagram", page.locator(".diagram").first)
    shot(page, "hk_desktop_table", page.locator("section.sec .table-wrap").first)
    overflow_check(page, "hk_1440", 1440)

    # ---------- AudioGrid desktop ----------
    page.goto(BASE + "products/audiogrid/", wait_until="networkidle")
    page.wait_for_timeout(450)
    report["checks"]["audiogrid_rows"] = {
        "main": page.locator('tbody[data-fill="audiogrid|main|"] tr').count(),
        "led": page.locator('tbody[data-fill="audiogrid|led|"] tr').count(),
    }
    shot(page, "audiogrid_desktop_top")
    shot(page, "audiogrid_desktop_models", page.locator("#panel-ag .models-grid"))
    shot(page, "audiogrid_desktop_diagram", page.locator("#panel-ag .diagram"))
    shot(page, "audiogrid_desktop_table", page.locator("#panel-ag .table-wrap"))
    page.click("#tab-led")
    page.wait_for_timeout(250)
    report["checks"]["audiogrid_tab_led_visible"] = page.locator("#panel-led").is_visible()
    shot(page, "audiogrid_desktop_led", page.locator("#panel-led"))
    page.goto(BASE + "products/audiogrid/#led", wait_until="networkidle")
    page.wait_for_timeout(450)
    report["checks"]["audiogrid_hash_led_visible"] = page.locator("#panel-led").is_visible()
    overflow_check(page, "audiogrid_1440", 1440)

    # ---------- Haeun desktop ----------
    page.goto(BASE + "products/haeun/", wait_until="networkidle")
    page.wait_for_timeout(450)
    report["checks"]["haeun_rows"] = page.locator('tbody[data-fill="haeun|budget|"] tr').count()
    shot(page, "haeun_desktop_top")
    shot(page, "haeun_desktop_prose_tables", page.locator(".prose").first)
    shot(page, "haeun_desktop_tables", page.locator("section.sec .table-wrap").first)
    page.locator("details#all summary").click()
    page.wait_for_timeout(200)
    report["checks"]["haeun_all_open"] = page.locator("details#all").get_attribute("open") is not None
    shot(page, "haeun_desktop_all", page.locator("details#all"))
    overflow_check(page, "haeun_1440", 1440)

    # ---------- Quote desktop ----------
    page.goto(BASE + "quote/?item=S1608&id=25003193&brand=audiogrid", wait_until="networkidle")
    page.wait_for_timeout(500)
    report["checks"]["quote_autofill"] = {
        "model": page.locator("#siModel").inner_text(),
        "id": page.locator("#siId").inner_text(),
        "price": page.locator("#siPrice").inner_text(),
        "vendor": page.locator("#siVendor").inner_text(),
        "select": page.input_value("#itemSelect"),
        "qty": page.input_value("#itemQty"),
    }
    shot(page, "quote_desktop_top")
    shot(page, "quote_desktop_form", page.locator(".form-card"))
    page.fill("#org", "○○고등학교")
    page.fill("#contact", "행정실 / 주무관 / 홍길동")
    page.fill("#email", "test@school.kr")
    page.fill("#itemQty", "S1608 × 1대")
    page.fill("#place", "본관 2층 방송실")
    page.fill("#due", "2026-12-26")
    page.check("#consent")
    page.click("button[type=submit]")
    page.wait_for_timeout(300)
    report["checks"]["quote_submit"] = {
        "status_visible": page.locator("#quoteStatus").is_visible(),
        "status": page.locator("#quoteStatus").inner_text()[:120],
        "summary_has_model": "S1608" in page.locator("#quoteSummary").inner_text(),
        "summary_head": page.locator("#quoteSummary").inner_text()[:260],
    }
    shot(page, "quote_desktop_after_submit", page.locator(".form-card"))
    overflow_check(page, "quote_1440", 1440)

    # ---------- MOBILE ----------
    for w in (360, 390, 430):
        mctx = browser.new_context(viewport={"width": w, "height": 800}, device_scale_factor=1, is_mobile=True, has_touch=True)
        mp = mctx.new_page()
        mp.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        mp.on("pageerror", lambda ex: errs.append(str(ex)))
        for name, url in (("home", ""), ("products", "products/"), ("hk", "products/hk-audio/"),
                          ("audiogrid", "products/audiogrid/"), ("haeun", "products/haeun/"), ("quote", "quote/?item=S1608&id=25003193&brand=audiogrid")):
            mp.goto(BASE + url, wait_until="networkidle")
            mp.wait_for_timeout(400)
            overflow_check(mp, f"{name}_{w}", w)
            if w == 390:
                shot(mp, f"{name}_mobile_top")
                if name == "home":
                    mp.locator("#products").scroll_into_view_if_needed()
                    shot(mp, "home_mobile_products", mp.locator("#products"))
                    shot(mp, "home_mobile_search", mp.locator("#search"))
                    shot(mp, "home_mobile_solutions", mp.locator("#solutions"))
                    shot(mp, "home_mobile_flow", mp.locator("#flow"))
                if name == "products":
                    shot(mp, "products_mobile_top_full", full=False)
                    mp.locator("#productList section.list-group").first.scroll_into_view_if_needed()
                    shot(mp, "products_mobile_list", mp.locator("#productList section.list-group").first)
                if name == "hk":
                    mp.locator(".models-grid").scroll_into_view_if_needed()
                    shot(mp, "hk_mobile_models", mp.locator(".models-grid"))
                    mp.locator(".diagram").first.scroll_into_view_if_needed()
                    shot(mp, "hk_mobile_diagram", mp.locator(".diagram").first)
                    mp.locator("details.fold").nth(1).scroll_into_view_if_needed()
                    shot(mp, "hk_mobile_table", mp.locator(".table-wrap").first)
                if name == "audiogrid":
                    mp.locator(".diagram").first.scroll_into_view_if_needed()
                    shot(mp, "audiogrid_mobile_diagram", mp.locator(".diagram").first)
                    mp.click("#tab-led")
                    mp.wait_for_timeout(200)
                    shot(mp, "audiogrid_mobile_led", mp.locator("#panel-led"))
                if name == "haeun":
                    mp.locator("details#all summary").scroll_into_view_if_needed()
                    shot(mp, "haeun_mobile_toggle", mp.locator("details#all"))
                if name == "quote":
                    mp.locator(".form-card").scroll_into_view_if_needed()
                    shot(mp, "quote_mobile_form", mp.locator(".form-card"))
                # open mobile menu
                if name == "home":
                    mp.locator("#menuBtn").click()
                    mp.wait_for_timeout(200)
                    shot(mp, "home_mobile_menu")
                    mp.locator("#menuBtn").click()
        mctx.close()

    report["console_errors"] = errs
    browser.close()

srv.shutdown()
(OUT / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in report.items() if k != "screens"}, ensure_ascii=False, indent=1)[:6000])
print("screens:", len(report["screens"]))
