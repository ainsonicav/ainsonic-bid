# bid.ainsonic.com — 아인소닉 조달·공공 사이트

(주)아인소닉이 운영하는 조달 전용 정적 사이트(HTML/CSS/JS) 완성본입니다.
`www.ainsonic.com`(민수·소매)과는 별도 저장소 `ainsonicav/ainsonic-bid` + GitHub Pages로 운영합니다.

## 폴더 구조

```
CNAME                         bid.ainsonic.com
_config.yml                   GitHub Pages(Jekyll) 제외 목록 (README·scripts 등 비공개)
index.html                    홈 — 조달 확인 띠, 주력 카드(HK Audio·AudioGrid), 예산 맞춤 대안(해은),
                              통합 검색, 용도별 SVG 블록도 4종, 3클릭 동선, 사업자·실적, 절차, FAQ
products/index.html           조달 등록 115품목 통합 목록·검색·필터
products/hk-audio/index.html  HK Audio 42품목 (스피커 20 + 브래킷 22 접힘 + 대응표)
products/audiogrid/index.html 삼아씨디에스 AudioGrid 30품목 + LED 안내전광판 6 (탭 2개)
products/haeun/index.html     유한해은 37품목 (요약표 2종 + 37품목 전체 보기 토글)
quote/index.html              견적·견본 요청 (?item=모델&id=식별번호&brand= 자동 채움)
404.html · robots.txt · sitemap.xml · llms.txt
data/products.json            품목 115건 단일 원본 (표·검색·견적 폼이 모두 이 파일을 읽음)
css/site.css · js/site.js     스타일·검색·표·탭·견적 폼 스크립트
assets/                       로고·파비콘·OG 이미지
scripts/build_products.py     프로젝트 원본 표 → data/products.json 생성
scripts/build_site.py         HTML 7장 + sitemap.xml 생성 (문구 수정 시 여기를 고치고 재실행)
scripts/toggle_prices.py      단가 공개/비공개 스위치 전환
scripts/validate_site.py      JSON·HTML·링크·SVG·고지 문구 자동 검증
```

## 로컬 미리보기

```bash
cd work/ainsonic-bid
python3 -m http.server 8080
# 브라우저에서 http://localhost:8080/ 접속
```
(`data/products.json`을 fetch로 읽으므로 file:// 로 직접 열지 말고 위처럼 로컬 서버로 엽니다.)

## 1. 배포 절차 (인호 님 또는 쓰기 권한 있는 곳에서)

> 작업 실행 시점 확인: Pickle의 GitHub 연결은 **새 저장소 생성**이 막혀 있었습니다
> (`gh repo create` → `Resource not accessible by integration (createRepository)`).
> 저장소만 한 번 만들면 기존 저장소 푸시 권한(admin/push)은 있습니다.

| # | 할 일 | 어디서 | 끝난 기준 |
|---|---|---|---|
| 1 | 새 저장소 `ainsonic-bid`(Public, README·gitignore 없이) 생성 | github.com → New repository | 저장소 주소가 생김 |
| 2 | `work/ainsonic-bid`을 그 저장소 `main` 브랜치로 푸시 (아래 명령) | 터미널/Pickle | 파일 7~8개+디렉터리가 올라감 |
| 3 | Settings → Pages → Source: Deploy from a branch → `main` / `/ (root)` → Save | GitHub 웹 | Pages가 표시됨 |
| 4 | Settings → Pages → Custom domain에 `bid.ainsonic.com` 입력 → Save | GitHub 웹 | `cname: bid.ainsonic.com` 표시 |
| 5 | DNS 관리처(도메인 등록기관)에서 **CNAME 레코드 추가: 호스트 `bid`, 값 `ainsonicav.github.io`** — 루트 A 레코드·`www`·`news`는 건드리지 않음 | 도메인 등록기관 DNS 화면 | `dig +short bid.ainsonic.com` → `ainsonicav.github.io` |
| 6 | 인증서 발급 대기 (보통 수분~수십 분) | GitHub Pages | Pages 설정 인증서 상태 `approved` |
| 7 | **Enforce HTTPS 켜기** | Settings → Pages | `curl -sI http://bid.ainsonic.com/` → 301 → https |
| 8 | Google Search Console·네이버 서치어드바이저에 `https://bid.ainsonic.com/` 별도 속성 등록 + `sitemap.xml` 제출 | 각 콘솔 | 속성 확인·사이트맵 수집 |

푸시 명령 예:

```bash
cd work/ainsonic-bid
git init -b main
git add -A
git -c user.name="ainsonicav" -c user.email="ainsonicav@gmail.com" commit -m "bid.ainsonic.com 조달 사이트 초기 게시"
git remote add origin https://github.com/ainsonicav/ainsonic-bid.git
git push -u origin main
```

배포 후 확인:

```bash
curl -sI https://bid.ainsonic.com/ | head -1          # 200
curl -sI http://bid.ainsonic.com/ | head -1           # 301
curl -s -o /dev/null -w "%{http_code}\n" https://bid.ainsonic.com/README.md   # 404 (_config.yml 제외)
curl -s https://bid.ainsonic.com/data/products.json | head -c 120
```

## 2. 품목·단가 수정 (관리자)

### 한 건 고치기 (가장 흔한 경우)
`data/products.json`의 `items` 배열에서 해당 항목을 고치고 저장 → 사이트 새로고침만 하면 끝(HTML 재생성 불필요). 사이트는 `products.json`을 `no-cache`로 다시 확인하므로 저장 후 바로 반영됩니다(브라우저·GitHub Pages CDN 캐시로 드물게 수 분 늦게 보일 수 있음).
항목 예:
```json
{ "no": 43, "id": "25003193", "brand": "audiogrid", "placement": "main", "category": "전관방송 주장비",
  "model": "S1608", "regName": "비상유닛, 삼아씨디에스, S1608, 16채널", "price": 5560000,
  "contractType": "다수공급자계약(MAS)", "contractEnd": "2027.09.30", "incoterm": "현장설치도",
  "manufacturer": "삼아씨디에스 유한회사", "note": "...", "checkedAt": "2026-12-16" }
```
- `price`는 숫자만(원, 쉼표 없이). `id`는 물품식별번호(중복 금지).
- 고친 뒤 반드시 검증: `python3 scripts/validate_site.py`
- 목록·검색·견적 폼·해은 37품목 전체 표·품목별 견적 버튼은 모두 `data/products.json`을 읽으므로 **JSON만 고치고 새로고침하면 자동 반영**됩니다.
- 홈 브랜드 카드의 단가 범위, 브랜드 페이지의 대표 모델 카드 5선(가격), 해은 요약표(표 A·표 B)의 숫자는 `scripts/build_site.py` 안에 정적으로 적혀 있습니다. 이 숫자를 바꾸려면 `build_site.py`의 해당 `price('...', '브랜드')` 값을 고친 뒤 `python3 scripts/build_site.py`를 다시 실행하세요. (품목을 늘리거나 줄일 때도 표는 JSON을 따르므로 문구·개수 요약만 손보면 됩니다.)

### 표 전체를 원본 문서에서 다시 만들기
`projects/조달-사이트-제품-목록.md`의 115건 표를 고친 뒤:
```bash
python3 scripts/build_products.py   # data/products.json 재생성 (주의: JSON 직접 수정분과 showPrices 는 초기화됨)
python3 scripts/build_site.py       # HTML 재생성(정적 단가·문구 반영)
python3 scripts/validate_site.py
```

### 단가 공개 ↔ 비공개 전환 (한 곳 플래그)
`data/products.json` 최상단의 **`"showPrices": true`** 하나만 `false`로 바꾸면 사이트 전체 단가가
`견적 시 안내` / `견적 문의`로 바뀝니다(표·검색 결과·대표 모델 카드·브랜드 카드 단가 범위·해은 요약표·견적 폼 자동 채움·이메일 초안까지 전부 반영, HTML 재생성 불필요).

브랜드별로 다르게 하려면 `brands` 안에 `showPrices`를 추가합니다. (없으면 전체 설정을 따름)
```json
"brands": {
  "hk-audio": { "label": "HK Audio", "legal": "삼아씨디에스 유한회사", "count": 42 },
  "audiogrid": { "label": "AudioGrid", "legal": "삼아씨디에스 유한회사", "count": 36 },
  "haeun": { "label": "해은", "legal": "(유)해은", "count": 37, "showPrices": false }
}
```
명령으로 바꾸려면:
```bash
python3 scripts/toggle_prices.py status          # 현재 상태
python3 scripts/toggle_prices.py off             # 전체 비공개
python3 scripts/toggle_prices.py on              # 전체 공개
python3 scripts/toggle_prices.py off haeun       # 해은만 비공개
python3 scripts/toggle_prices.py inherit haeun   # 해은을 전체 설정에 따르게
```

### 계약종료일이 지나면
계약종료(삼아씨디에스 72건·해은 37건 `2027.09.30`, LED 6건 `2029.02.28`) 후에는 해당 품목의 `contractEnd`를 갱신하거나
`soldOut` 같은 플래그를 두지 않은 현재 구조에서는 품목을 `items`에서 빼거나 `note`에 `계약 종료`를 적고 `build_site.py`의 대표 카드에서 제외합니다. 분기 1회 나라장터 종합쇼핑몰에서 단가·계약종료를 재조회해 `checkedAt`을 갱신하세요.

### 문구·레이아웃 수정
메인 문구·섹션 구성은 `scripts/build_site.py`에 있습니다. 고친 뒤 `python3 scripts/build_site.py` → `validate_site.py`.
스타일은 `css/site.css`, 동작은 `js/site.js`.

## 3. 지켜야 할 문구 규칙 (수정 시)

- **조달청·나라장터 공식 사이트 아님** 고지와 **조회일 2026-12-16 / 변동 가능** 문구를 푸터·표에서 빼지 않습니다.
- **계약자 ≠ 아인소닉**: 물품 계약자는 삼아씨디에스 유한회사·(유)해은, 아인소닉은 계약자가 아닌 설치·시공·사후관리 상담 업체.
- "공식 시공 파트너", "조달청 지정", "인증" 같은 미확인 표현 금지. "설치·세팅·시운전·사후관리 상담" 수준 유지.
- 해은은 **예산 맞춤 대안**이라는 중립 표현만. 품질 비교·부정 표현 금지.
- AudioGrid는 "조달 등록명: 삼아씨디에스" 병기, "오디오그리드로 검색하세요" 금지.
- 제조사 도면·사진 복제 금지(블록도는 직접 그린 SVG, 출처 링크만).

## 4. 아직 확인이 필요한 항목 (게시 전에 확인 권장)

- 조달 단가의 **부가세 포함 여부**, 해은 조달수수료 표기 → 확인 전까지 "조달서에 명기" 문구로만 안내.
- 삼아씨디에스 라인 설치·시공 관계(현재 "설치·시공 상담"으로 표기).
- LED 안내전광판 6품목의 설치 조건(납품장소 하차도).
- 대표 모델 제품 사진(제조사 사용 허락 후 교체), 시공 사례 사진(3장+동의 확보 후 `/cases/` 추가).
- 자격·등록 서류(정보통신공사업 등록, 중소기업확인서 등) 보유 현황.
- 분석 도구: 호스트별 GA4 스트림 생성 후 `js/analytics.js` 추가 예정(현재 미삽입 — www 측정 ID로 유입되지 않게 함).
- 단가 비공개 전환은 사이트 본문(표·카드·요약표·견적 폼)에만 적용됩니다. `llms.txt`·meta 설명(`build_site.py`)·README에 적힌 2026-12-16 기준 숫자는 별도 문서이므로, 비공개로 돌릴 때는 `llms.txt`의 단가 언급도 함께 정리하세요.
- `scripts/review_shots.py`는 로컬 서버 + headless Chromium으로 스크린샷·검색/탭/견적 자동 채움·가로 넘침을 점검하는 선택 도구입니다(Playwright 필요, 배포에는 쓰지 않음).
