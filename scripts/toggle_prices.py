#!/usr/bin/env python3
"""단가 공개 스위치를 바꾸는 보조 스크립트.

사용 예:
  python3 scripts/toggle_prices.py off              # 전체 단가 숨김 (견적 시 안내로 표시)
  python3 scripts/toggle_prices.py on               # 전체 단가 표시
  python3 scripts/toggle_prices.py off haeun        # 해은만 숨김
  python3 scripts/toggle_prices.py on haeun         # 해은만 표시
  python3 scripts/toggle_prices.py inherit haeun    # 해은을 전체 설정에 따르게 되돌림
  python3 scripts/toggle_prices.py status           # 현재 상태 보기
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data/products.json"
BRANDS = ("hk-audio", "audiogrid", "haeun")


def main():
    data = json.loads(P.read_text(encoding="utf-8"))
    args = [a.strip() for a in sys.argv[1:] if a.strip()]
    if not args or args[0] == "status":
        print("전체 showPrices:", data.get("showPrices", True))
        for b in BRANDS:
            print(f"  {b}: {data['brands'][b].get('showPrices', '(전체 설정 따름)')}")
        return
    mode = args[0].lower()
    if mode not in ("on", "off", "inherit"):
        print(__doc__)
        sys.exit(1)
    if len(args) >= 2:
        b = args[1].lower()
        if b not in BRANDS:
            print("브랜드는 hk-audio, audiogrid, haeun 중 하나여야 합니다.")
            sys.exit(1)
        if mode == "inherit":
            data["brands"][b].pop("showPrices", None)
            msg = f"{b}: 전체 설정을 따름"
        else:
            data["brands"][b]["showPrices"] = (mode == "on")
            msg = f"{b}: {'표시' if mode == 'on' else '숨김(견적 시 안내)'}"
    else:
        data["showPrices"] = (mode == "on")
        msg = f"전체: {'표시' if mode == 'on' else '숨김(견적 시 안내)'}"
    P.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("완료 —", msg)
    print("사이트는 새로고침하면 바로 반영됩니다(정적 HTML 재생성 불필요).")


if __name__ == "__main__":
    main()
