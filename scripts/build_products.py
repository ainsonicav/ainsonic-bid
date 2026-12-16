#!/usr/bin/env python3
"""projects/조달-사이트-제품-목록.md 의 115건 표를 data/products.json 으로 변환한다.
원본 표(행 1~115)를 그대로 옮기며, 브래킷 대응 모델은 구성도 문서 §4 에서 보강한다."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
src = (ROOT / 'projects/조달-사이트-제품-목록.md').read_text(encoding='utf-8')

compat = {
    'U Bracket VR 10810': 'VR2-10810',
    'U Bracket VR 11210': 'VR2-11210',
    'U Bracket VR 11214': 'VR2-11214',
    'U Bracket VR 11510': 'VR2-11510',
    'U Bracket VR 11514': 'VR2-11514',
    'U Bracket VR 21214': 'VR2-21214',
    'WALL PLATE': 'VORTIS 전 모델 (벽면·천장, 5° 단위 회전)',
    'Speaker Tilt Angle': 'VORTIS 전 모델 (5° 단위, 최대 45° 틸트)',
    'Cluster plate 0° VR(2)-10810': 'VR2-10810 클러스터 전용',
    'Cluster plate 10° VR(2)-10810': 'VR2-10810 클러스터 전용',
    'Cluster extension plate for cluster panels 0° VR(2)-10810': 'VR2-10810 클러스터 전용',
    'Cluster extension plate for cluster panels 10° VR(2)-10810': 'VR2-10810 클러스터 전용',
    'Cluster plate 0° VORTIS (2)': 'VR 10810을 제외한 VORTIS 전 모델',
    'Cluster plate 10° VORTIS (2)': 'VR 10810을 제외한 VORTIS 전 모델',
    'Cluster extension plate for cluster panels 0° VORTIS (2)': 'VR 10810을 제외한 VORTIS 전 모델',
    'Cluster extension plate for cluster panels 10° VORTIS (2)': 'VR 10810을 제외한 VORTIS 전 모델',
    'TB-X8': 'CX 8 (L 브래킷, 측면 M8 2볼트, 틸트 조정)',
    'TB-XNQ': 'CX 12 · CX 15 (틸트 브래킷)',
    'C-GSA': 'COSMO C 6 · C 8 · C 10 (그라운드스택 어댑터)',
    'CRF-PB': 'COSMO C 6 · C 8 · C 10 (풀백·각도 프레임)',
    'CRF-60': 'COSMO C 6 · C 8 · C 10 (플라잉 프레임, MWL 350kg)',
    'CRF-80': 'COSMO C 6 · C 8 · C 10 · CF 118 (플라잉 프레임, MWL 700kg)',
}

rows = []
rowre = re.compile(r'^\|\s*(\d+)\s*\|(.+)\|\s*$')
for line in src.splitlines():
    m = rowre.match(line.strip())
    if not m:
        continue
    n = int(m.group(1))
    if not (1 <= n <= 115):
        continue
    cells = [c.strip() for c in m.group(2).split('|')]
    if len(cells) != 8:
        print('BAD cells', n, len(cells), cells[:2], file=sys.stderr)
        continue
    cat, model, reg, pid, price, ctype, cend, note = cells
    # 과장·최상급 표현 완화(사실 관계는 유지)
    note = (note.replace('등록 스피커 중 최고 출력', '등록 스피커 20종 중 최대 출력')
                .replace('등록 스피커 중 최고가', '등록 스피커 20종 중 가장 높은 등록 단가')
                .replace('앰프 최고가', '앰프 9종 중 가장 높은 등록 단가')
                .replace('전광판 최고가', '전광판 6종 중 가장 높은 등록 단가')
                .replace('GOB 최저가', 'GOB 4종 중 가장 낮은 등록 단가')
                .replace('등록 스피커 최저가', '등록 스피커 26종 중 가장 낮은 등록 단가')
                .replace('등록 스피커 최고가', '등록 스피커 26종 중 가장 높은 등록 단가'))
    price = int(price.replace(',', '').replace('원', ''))
    if n <= 42:
        brand, brand_label, placement = 'hk-audio', 'HK Audio', 'main'
        manufacturer, incoterm = '삼아씨디에스 유한회사', '현장설치도'
        contract_type = '다수공급자계약(MAS)'
    elif n <= 72:
        brand, brand_label, placement = 'audiogrid', 'AudioGrid', 'main'
        manufacturer, incoterm = '삼아씨디에스 유한회사', '현장설치도'
        contract_type = '다수공급자계약(MAS)'
    elif n <= 78:
        brand, brand_label, placement = 'audiogrid', 'LED 안내전광판', 'led'
        manufacturer, incoterm = '삼아씨디에스 유한회사', '납품장소 하차도'
        contract_type = '다수공급자계약(MAS) · 중소기업자간경쟁제품'
    else:
        brand, brand_label, placement = 'haeun', '해은', 'budget'
        manufacturer = '(유)해은'
        incoterm = '납품장소 하차도' if model == 'YM-01' else '현장설치도'
        contract_type = '제3자단가계약(다수공급자계약)'
    obj = {
        'no': n, 'id': pid, 'brand': brand, 'brandLabel': brand_label,
        'placement': placement, 'category': cat, 'model': model,
        'regName': reg, 'price': price, 'contractType': contract_type,
        'contractEnd': cend, 'incoterm': incoterm, 'manufacturer': manufacturer,
        'note': note, 'checkedAt': '2026-12-16',
    }
    if brand == 'haeun':
        obj['priorityPurchase'] = True
    if model in compat:
        obj['compat'] = compat[model]
    rows.append(obj)

assert len(rows) == 115, len(rows)
assert len({r['id'] for r in rows}) == 115
assert [r['no'] for r in rows] == list(range(1, 116))

out = {
    'checkedAt': '2026-12-16',
    # 단가 공개 스위치: false 로 바꾸면 사이트 전체 단가가 '견적 시 안내'로 바뀐다.
    # 브랜드별로 다르게 하려면 brands.<hk-audio|audiogrid|haeun>.showPrices 에 true/false 를 추가한다.
    'showPrices': True,
    'source': '나라장터 종합쇼핑몰 공개 정보 (2026-12-16 조회)',
    'note': '표시 단가는 2026-12-16 나라장터 종합쇼핑몰 표시 단가입니다. 계약 갱신·단가 조정으로 달라질 수 있습니다. 부가세 포함 여부는 확인 중입니다.',
    'count': len(rows),
    'brands': {
        'hk-audio': {'label': 'HK Audio', 'legal': '삼아씨디에스 유한회사', 'count': 42},
        'audiogrid': {'label': 'AudioGrid', 'legal': '삼아씨디에스 유한회사', 'count': 36},
        'haeun': {'label': '해은', 'legal': '(유)해은', 'count': 37},
    },
    'items': rows,
}
out_path = ROOT / 'work/ainsonic-bid/data/products.json'
out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('wrote', out_path, len(rows))
for b in ('hk-audio', 'audiogrid', 'haeun'):
    xs = [r for r in rows if r['brand'] == b]
    print(b, len(xs), min(r['price'] for r in xs), max(r['price'] for r in xs))
print('led', sum(1 for r in rows if r['placement'] == 'led'))
