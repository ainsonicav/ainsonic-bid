/* 아인소닉 조달·공공 (bid.ainsonic.com) — 공통 스크립트
   모든 페이지가 data/products.json 한 파일을 읽어 표·검색·견적 폼에 같은 값을 쓴다. */
(function () {
  'use strict';

  var base = document.body.getAttribute('data-base') || './';
  var DATA = null;
  var dataPromise = null;

  function loadData() {
    if (DATA) return Promise.resolve(DATA);
    if (!dataPromise) {
      dataPromise = fetch(base + 'data/products.json', { cache: 'no-cache' }).then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      }).then(function (json) {
        DATA = json;
        return DATA;
      });
    }
    return dataPromise;
  }

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function norm(s) {
    return String(s == null ? '' : s).toLowerCase().replace(/\s+/g, '');
  }
  function fmtPrice(n) {
    return Number(n).toLocaleString('ko-KR') + '원';
  }

  /* 단가 공개 스위치: data/products.json 의 showPrices(전체) / brands.<b>.showPrices(브랜드별) */
  function priceVisible(it) {
    var def = !(DATA && DATA.showPrices === false);
    var b = DATA && DATA.brands && DATA.brands[it.brand];
    if (b && typeof b.showPrices === 'boolean') return b.showPrices;
    return def;
  }
  function fmtPriceOr(it) {
    return priceVisible(it) ? fmtPrice(it.price) : '견적 시 안내';
  }
  function applyPriceFlags() {
    var brands = ['hk-audio', 'audiogrid', 'haeun'];
    var allOff = true;
    brands.forEach(function (brand) {
      var def = DATA.showPrices !== false;
      var b = DATA.brands && DATA.brands[brand];
      var on = (b && typeof b.showPrices === 'boolean') ? b.showPrices : def;
      document.documentElement.classList.toggle('price-off-' + brand, !on);
      if (on) allOff = false;
    });
    document.documentElement.classList.toggle('all-prices-off', allOff);
  }
  function debounce(fn, ms) {
    var t;
    return function () {
      var a = arguments, self = this;
      clearTimeout(t);
      t = setTimeout(function () { fn.apply(self, a); }, ms || 120);
    };
  }

  var EXTRA = {
    'hk-audio': 'hk오디오 hkaudio hk audio 삼아사운드 삼아씨디에스 스피커 브래킷 vortis cosmo contour',
    'audiogrid': '오디오그리드 audiogrid 전관방송 삼아씨디에스 비상유닛 앰프 믹서 매트릭스 리모트',
    'led': '전광판 led 안내전광판 삼아씨디에스',
    'haeun': '해은 유한해은 예산 맞춤'
  };

  function searchText(it) {
    var extra = it.placement === 'led' ? EXTRA.led : (EXTRA[it.brand] || '');
    return norm([
      it.model, it.regName, it.id, it.category, it.brandLabel, it.manufacturer,
      it.note, it.compat || '', it.contractType, extra
    ].join(' '));
  }

  function matches(it, q) {
    var tokens = String(q || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (!tokens.length) return true;
    var hay = searchText(it);
    return tokens.every(function (t) { return hay.indexOf(norm(t)) !== -1; });
  }

  function quoteHref(it) {
    return base + 'quote/?item=' + encodeURIComponent(it.model) +
      '&id=' + encodeURIComponent(it.id) + '&brand=' + encodeURIComponent(it.brand);
  }

  function brandBadge(it) {
    if (it.placement === 'led') return '<span class="badge badge-amber">LED</span>';
    if (it.brand === 'hk-audio') return '<span class="badge badge-navy">HK Audio</span>';
    if (it.brand === 'audiogrid') return '<span class="badge badge-teal">AudioGrid</span>';
    return '<span class="badge badge-gray">해은</span>';
  }


  /* ---------- 썸네일: 실제 제품 이미지(확인된 것만) → 카테고리 대표 이미지 폴백 ---------- */
  var CATEGORY_THUMB = {
    '스피커': 'speaker', '브래킷': 'bracket',
    '전관방송 주장비': 'pa-main', '전관방송 앰프': 'pa-amp', '전관방송 옵션모듈': 'module',
    'LED 안내전광판': 'led', '오디오앰프': 'amp', '오디오믹서': 'mixer',
    '이퀄라이저': 'eq', '마이크로폰': 'mic'
  };
  /* 모델명이 정확히 일치하는 제조사 공식 이미지만 여기에 넣는다. 없으면 카테고리 이미지. */
  var ITEM_THUMB = {
    'VR2-10810': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/install-sound/vortis-2/conversions/hk-audio-vr2-10810-front-detail.jpg',
    'VR2-10810 100V': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/install-sound/vortis-2/conversions/hk-audio-vr2-10810-front-detail.jpg',
    'VR2-11210': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/install-sound/vortis-2/conversions/hk-audio-vr2-11210-front-detail.jpg',
    'VR2-11510': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/install-sound/vortis-2/conversions/hk-audio-vr2-11510-front-detail.jpg',
    'VR2-11214': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/install-sound/vortis-2/conversions/hk-audio-vr2-11214-front-detail.jpg',
    'VR2-11514': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/install-sound/vortis-2/conversions/hk-audio-vr2-11514-front-detail.jpg',
    'VR2-21214': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/install-sound/vortis-2/conversions/hk-audio-vr2-21214-front-detail.jpg',
    'CX 8 L': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/contour-x/cx8/conversions/hk-audio-cx8-front-detail.jpg',
    'CX 8 R': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/contour-x/cx8/conversions/hk-audio-cx8-front-detail.jpg',
    'CX 12 L': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/contour-x/cx12/conversions/hk-audio-cx12-front-detail.jpg',
    'CX 12 R': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/contour-x/cx12/conversions/hk-audio-cx12-front-detail.jpg',
    'CX 15 L': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/contour-x/cx15/conversions/hk-audio-cx15-front-detail.jpg',
    'CX 15 R': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/contour-x/cx15/conversions/hk-audio-cx15-front-detail.jpg',
    'CX 210 LT': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/contour-x/cx210lt/conversions/hk-audio-contour-x-210-lt-front-detail.jpg',
    'C 6': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/cosmo/c6/conversions/hk-audio-cosmo-c6-front-detail.jpg',
    'C 8': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/cosmo/c8/conversions/hk-audio-cosmo-c8-front-detail.jpg',
    'C 10': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/cosmo/c10/conversions/hk-audio-cosmo-c10-front-detail.jpg',
    'CS 118': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/contour-x/c-sub-118/conversions/hk-audio-c-sub-118-front-detail.jpg',
    'CS 218': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/contour-x/c-sub-218/conversions/hk-audio-c-sub-218-front-detail.jpg',
    'CF 118': 'https://hkaudio-production-dms.s3.eu-central-1.amazonaws.com/files/shares/concert-sound/cosmo/cf118/conversions/hk-audio-cosmo-cf118-front-detail.jpg'
  };
  function categoryThumb(it) {
    return base + 'assets/thumbs/' + (CATEGORY_THUMB[it.category] || 'speaker') + '.svg';
  }
  function thumbHtml(it, cls) {
    var real = ITEM_THUMB[it.model];
    var src = real || categoryThumb(it);
    var badgeText = !real ? '카테고리 대표 이미지'
      : (/^CX (8|12|15) [LR]$/.test(it.model) ? '제품 이미지 · L/R 공통'
      : (it.model === 'VR2-10810 100V' ? '제품 이미지 · 동일 모델' : '제품 이미지'));
    var label = '<span class="thumb-badge">' + badgeText + '</span>';
    var alt = esc(it.model) + ' ' + esc(it.category) + (real ? ' 제품 이미지' : ' 카테고리 대표 이미지');
    return '<span class="thumb-box ' + (cls || '') + '">' +
      '<img src="' + esc(src) + '" alt="' + alt + '" loading="lazy" decoding="async" ' +
      'onerror="this.onerror=null;this.src=\'' + esc(categoryThumb(it)) + '\'">' + label + '</span>';
  }

  function resultHtml(it) {
    return '<div class="result">' + thumbHtml(it, 'thumb-result') +
      '<div class="r-main"><b>' + esc(it.model) + ' ' + brandBadge(it) + '</b>' +
      '<small>' + esc(it.category) + ' · ' + esc(it.manufacturer) + '</small></div>' +
      '<div class="r-reg">' + esc(it.regName) +
      '<br><span class="muted">식별번호 ' + esc(it.id) + ' · 계약종료 ' + esc(it.contractEnd) + '</span></div>' +
      '<div class="r-right"><span class="r-price">' + fmtPriceOr(it) + '</span>' +
      '<a class="btn btn-main btn-sm" href="' + quoteHref(it) + '">견적 요청</a></div>' +
      '</div>';
  }

  function contractHtml(ct) {
    return esc(ct).replace(/ · /g, '<br>');
  }

  function rowHtml(it) {
    var compat = it.compat ? '<br><span class="muted">대응: ' + esc(it.compat) + '</span>' : '';
    var inc = it.incoterm === '납품장소 하차도' ? '<span class="badge badge-amber">하차도</span> ' : '';
    return '<tr id="item-' + esc(it.id) + '">' +
      '<td data-label="이미지" class="thumb-cell">' + thumbHtml(it) + '</td>' +
      '<td data-label="분류" class="cat">' + esc(it.category) + '</td>' +
      '<td data-label="모델명" class="model">' + esc(it.model) + '</td>' +
      '<td data-label="조달 등록 품명" class="reg">' + esc(it.regName) + '</td>' +
      '<td data-label="식별번호" class="id">' + esc(it.id) + '</td>' +
      '<td data-label="단가(원)" class="num price">' + fmtPriceOr(it) + '</td>' +
      '<td data-label="조달 구분 · 계약종료" class="contract">' + contractHtml(it.contractType) + '<br><span class="muted small">~' + esc(it.contractEnd) + '</span></td>' +
      '<td data-label="비고" class="note">' + inc + esc(it.note) + compat + '</td>' +
      '<td data-label="견적" class="q"><a class="btn btn-main btn-sm" href="' + quoteHref(it) + '">견적 요청</a></td>' +
      '</tr>';
  }

  function rowsHtml(items) {
    if (!items.length) return '<tr><td colspan="9" class="muted">해당하는 품목이 없습니다.</td></tr>';
    return items.map(rowHtml).join('');
  }

  /* ---------- 모바일 메뉴 ---------- */
  function initMenu() {
    var btn = document.getElementById('menuBtn');
    var menu = document.getElementById('menu');
    if (!btn || !menu) return;
    btn.addEventListener('click', function () {
      var open = menu.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? '메뉴 닫기' : '메뉴 열기');
    });
    menu.addEventListener('click', function (e) {
      if (e.target.closest('a')) {
        menu.classList.remove('open');
        btn.setAttribute('aria-expanded', 'false');
      }
    });
  }

  /* ---------- 표 채우기: <tbody data-fill="brand|placement|category"> ---------- */
  function initFill() {
    var nodes = document.querySelectorAll('[data-fill]');
    if (!nodes.length) return;
    loadData().then(function (d) {
      nodes.forEach(function (el) {
        var spec = (el.getAttribute('data-fill') || '').split('|');
        var brand = spec[0] || '', placement = spec[1] || '', cat = spec[2] || '';
        var items = d.items.filter(function (it) {
          if (brand && it.brand !== brand) return false;
          if (placement && it.placement !== placement) return false;
          if (cat && it.category !== cat) return false;
          return true;
        });
        el.innerHTML = rowsHtml(items);
      });
    }).catch(function () {
      nodes.forEach(function (el) {
        el.innerHTML = '<tr><td colspan="9" class="muted">품목 데이터를 불러오지 못했습니다. 새로고침하거나 이메일(ainsonicav@gmail.com)로 문의해 주세요.</td></tr>';
      });
    });
  }

  /* ---------- 홈 통합 검색 ---------- */
  function initHomeSearch() {
    var input = document.getElementById('homeSearch');
    if (!input) return;
    var results = document.getElementById('homeResults');
    var meta = document.getElementById('homeMeta');
    var more = document.getElementById('homeMore');

    var render = function () {
      var q = input.value.trim();
      if (!q) {
        results.innerHTML = '';
        meta.textContent = '';
        if (more) more.hidden = true;
        return;
      }
      var found = DATA.items.filter(function (it) { return matches(it, q); });
      meta.innerHTML = '검색어 <b>' + esc(q) + '</b> · <b>' + found.length + '</b>건';
      if (!found.length) {
        results.innerHTML = '<div class="result"><div class="r-main"><b>검색 결과가 없습니다</b>' +
          '<small>모델명·식별번호·품목명으로 다시 검색해 보세요. 예: S1608, VR2-10810, 25003193, 삼아씨디에스, 해은</small></div></div>';
        if (more) more.hidden = true;
        return;
      }
      var top = found.slice(0, 12);
      results.innerHTML = top.map(resultHtml).join('');
      if (more) {
        more.hidden = found.length <= 12;
        more.href = base + 'products/?q=' + encodeURIComponent(q);
        more.textContent = '전체 ' + found.length + '건 보기 →';
      }
    };

    input.addEventListener('input', debounce(render, 140));
    document.querySelectorAll('[data-search-chip]').forEach(function (b) {
      b.addEventListener('click', function () {
        input.value = b.getAttribute('data-search-chip');
        input.focus();
        render();
      });
    });
    var params = new URLSearchParams(location.search);
    if (params.get('q')) { input.value = params.get('q'); render(); }

    loadData().then(render).catch(function () {});
  }

  /* ---------- /products/ 통합 목록 ---------- */
  function initProductsList() {
    var root = document.getElementById('productList');
    if (!root) return;
    var search = document.getElementById('productSearch');
    var countEl = document.getElementById('productCount');
    var catSel = document.getElementById('filterCat');
    var priceSel = document.getElementById('filterPrice');
    var brandBtns = document.querySelectorAll('[data-brand-filter]');
    var empty = document.getElementById('productEmpty');
    var state = { q: '', brand: 'all', cat: 'all', price: 'all' };

    var groups = [
      { key: 'hk-audio', title: '주력 ① — 삼아사운드 HK Audio', desc: '삼아씨디에스 유한회사 계약 · 다수공급자계약(MAS) · ~2027.09.30 · 42품목',
        test: function (it) { return it.brand === 'hk-audio'; } },
      { key: 'audiogrid', title: '주력 ② — 삼아씨디에스 AudioGrid 전관방송', desc: '삼아씨디에스 유한회사 계약 · 다수공급자계약(MAS) · ~2027.09.30 · 30품목',
        test: function (it) { return it.brand === 'audiogrid' && it.placement === 'main'; } },
      { key: 'led', title: '삼아씨디에스 — LED 안내전광판', desc: '삼아씨디에스 유한회사 계약 · 다수공급자계약(MAS) · ~2029.02.28 · 6품목 · 인도조건 납품장소 하차도',
        test: function (it) { return it.placement === 'led'; } },
      { key: 'haeun', title: '예산 맞춤 대안 — 유한해은', desc: '(유)해은 계약 · 제3자단가계약(다수공급자계약) · 우선(의무)구매대상 · ~2027.09.30 · 37품목',
        test: function (it) { return it.brand === 'haeun'; } }
    ];

    function priceOk(it) {
      if (state.price === 'all') return true;
      if (state.price === 'lt50') return it.price < 500000;
      if (state.price === '50-200') return it.price >= 500000 && it.price < 2000000;
      if (state.price === '200-500') return it.price >= 2000000 && it.price < 5000000;
      if (state.price === 'gte500') return it.price >= 5000000;
      return true;
    }
    function brandOk(it) {
      if (state.brand === 'all') return true;
      if (state.brand === 'audiogrid') return it.brand === 'audiogrid';
      if (state.brand === 'led') return it.placement === 'led';
      return it.brand === state.brand;
    }

    function render() {
      var all = DATA.items.filter(function (it) {
        return brandOk(it) && (state.cat === 'all' || it.category === state.cat) &&
          priceOk(it) && matches(it, state.q);
      });
      countEl.innerHTML = '총 <b>' + all.length + '</b> / 115품목';
      var html = '';
      groups.forEach(function (g) {
        var items = all.filter(g.test);
        if (!items.length) return;
        html += '<section class="list-group" aria-label="' + esc(g.title) + '">' +
          '<div class="tbl-tools"><div><h3 style="margin:0">' + esc(g.title) + '</h3>' +
          '<div class="small muted">' + esc(g.desc) + ' · 현재 ' + items.length + '건</div></div>' +
          '<a class="btn btn-outline btn-sm" href="' + brandGroupHref(g.key) + '">브랜드 페이지 →</a></div>' +
          '<div class="table-wrap cards-wrap"><table class="tbl cards cards-fancy"><thead><tr>' +
          '<th scope="col">분류</th><th scope="col">모델명</th><th scope="col">조달 등록 품명</th>' +
          '<th scope="col">식별번호</th><th scope="col" class="num">단가(원)</th>' +
          '<th scope="col">조달 구분 · 계약종료</th><th scope="col">비고</th><th scope="col">견적</th>' +
          '</tr></thead><tbody>' + rowsHtml(items) + '</tbody></table></div>' +
          '<p class="tbl-foot">표시 단가는 2026-12-16 나라장터 종합쇼핑몰 표시 단가입니다. 계약 갱신·단가 조정으로 달라질 수 있습니다.</p>' +
          '</section>';
      });
      root.innerHTML = html;
      if (empty) empty.hidden = !!html;
    }

    function brandGroupHref(key) {
      if (key === 'hk-audio') return base + 'products/hk-audio/';
      if (key === 'haeun') return base + 'products/haeun/';
      return base + 'products/audiogrid/';
    }

    loadData().then(function (d) {
      // 카테고리 옵션
      var cats = [];
      d.items.forEach(function (it) { if (cats.indexOf(it.category) === -1) cats.push(it.category); });
      catSel.innerHTML = '<option value="all">전체 분류</option>' + cats.map(function (c) {
        return '<option value="' + esc(c) + '">' + esc(c) + '</option>';
      }).join('');

      var params = new URLSearchParams(location.search);
      if (params.get('q')) { state.q = params.get('q'); search.value = state.q; }
      if (params.get('brand')) {
        var b = params.get('brand');
        if (b === 'hk-audio' || b === 'audiogrid' || b === 'haeun') {
          state.brand = b;
          brandBtns.forEach(function (x) {
            var on = x.getAttribute('data-brand-filter') === b;
            x.setAttribute('aria-pressed', on ? 'true' : 'false');
            x.classList.toggle('is-on', on);
          });
        }
      }
      if (params.get('cat')) state.cat = params.get('cat');
      if (params.get('cat') && Array.prototype.some.call(catSel.options, function (o) { return o.value === params.get('cat'); })) {
        catSel.value = params.get('cat');
      }
      render();

      search.addEventListener('input', debounce(function () { state.q = search.value; render(); }, 140));
      catSel.addEventListener('change', function () { state.cat = catSel.value; render(); });
      priceSel.addEventListener('change', function () { state.price = priceSel.value; render(); });
      brandBtns.forEach(function (btn) {
        btn.addEventListener('click', function () {
          state.brand = btn.getAttribute('data-brand-filter');
          brandBtns.forEach(function (x) {
            var on = x === btn;
            x.setAttribute('aria-pressed', on ? 'true' : 'false');
            x.classList.toggle('is-on', on);
          });
          render();
        });
      });
    }).catch(function () {
      root.innerHTML = '<div class="notice"><b>품목 데이터를 불러오지 못했습니다.</b> 새로고침하거나 이메일(ainsonicav@gmail.com)로 문의해 주세요.</div>';
    });
  }

  /* ---------- 탭 ---------- */
  function initTabs() {
    document.querySelectorAll('[data-tabs]').forEach(function (root) {
      var btns = Array.prototype.slice.call(root.querySelectorAll('[role="tab"]'));
      var panels = Array.prototype.slice.call(root.querySelectorAll('[role="tabpanel"]'));
      function select(btn) {
        btns.forEach(function (b) {
          var on = b === btn;
          b.setAttribute('aria-selected', on ? 'true' : 'false');
          b.setAttribute('tabindex', on ? '0' : '-1');
        });
        panels.forEach(function (p) {
          p.hidden = p.id !== btn.getAttribute('aria-controls');
        });
      }
      btns.forEach(function (b, i) {
        b.addEventListener('click', function () { select(b); });
        b.addEventListener('keydown', function (e) {
          if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
            e.preventDefault();
            var next = btns[(i + (e.key === 'ArrowRight' ? 1 : btns.length - 1)) % btns.length];
            next.focus(); select(next);
          }
        });
      });
      var initial = btns.filter(function (b) { return b.getAttribute('aria-selected') === 'true'; })[0] || btns[0];
      if (initial) select(initial);
      function selectByHash() {
        var h = (location.hash || '').replace('#', '');
        if (!h) return;
        var hit = btns.filter(function (b) { return b.getAttribute('data-hash') === h; })[0];
        if (hit) {
          select(hit);
          var target = document.getElementById(h);
          if (target && target.scrollIntoView) target.scrollIntoView({ block: 'start' });
        }
      }
      window.addEventListener('hashchange', selectByHash);
      selectByHash();
    });
  }

  /* ---------- 견적 문의 폼 ---------- */
  function initQuote() {
    var form = document.getElementById('quoteForm');
    if (!form) return;
    var sel = document.getElementById('itemSelect');
    var status = document.getElementById('quoteStatus');
    var summary = document.getElementById('quoteSummary');
    var copyBtn = document.getElementById('copySummary');
    var current = null;

    function setText(id, val) {
      var el = document.getElementById(id);
      if (el) el.textContent = val || '—';
    }

    function fillSelected(it) {
      current = it || null;
      setText('siBrand', it ? (it.placement === 'led' ? '삼아씨디에스 LED 안내전광판' : (it.brand === 'hk-audio' ? 'HK Audio' : it.brand === 'audiogrid' ? 'AudioGrid 전관방송' : '해은 (예산 맞춤 대안)')) : '');
      setText('siModel', it ? it.model : '');
      setText('siId', it ? it.id : '');
      setText('siPrice', it ? (priceVisible(it) ? fmtPrice(it.price) + ' (2026-12-16 기준)' : '견적 시 안내 (비공개 설정)') : '');
      setText('siContract', it ? it.contractType + ' · ~' + it.contractEnd : '');
      setText('siVendor', it ? it.manufacturer : '');
      setText('siIncoterm', it ? it.incoterm : '');
      setText('siRegName', it ? it.regName : '');
      var qty = document.getElementById('itemQty');
      if (qty && it && !qty.dataset.touched) {
        qty.value = it.model + ' × ';
      }
    }

    loadData().then(function (d) {
      var labels = [
        ['hk-audio', 'main', 'HK Audio (삼아씨디에스 유한회사)'],
        ['audiogrid', 'main', 'AudioGrid 전관방송 (삼아씨디에스 유한회사)'],
        ['audiogrid', 'led', 'LED 안내전광판 (삼아씨디에스 유한회사)'],
        ['haeun', 'budget', '해은 (유한해은 · 예산 맞춤 대안)']
      ];
      var html = '<option value="">— 품목을 선택해 주세요 (또는 아래에 직접 입력) —</option>';
      labels.forEach(function (l) {
        var items = d.items.filter(function (it) {
          return it.brand === l[0] && it.placement === l[1];
        });
        if (!items.length) return;
        html += '<optgroup label="' + esc(l[2]) + '">' + items.map(function (it) {
          return '<option value="' + esc(it.id) + '">' + esc(it.model) + ' — ' + esc(it.regName) + (priceVisible(it) ? ' — ' + fmtPrice(it.price) : '') + '</option>';
        }).join('') + '</optgroup>';
      });
      sel.innerHTML = html;

      var params = new URLSearchParams(location.search);
      var wantId = params.get('id');
      var wantItem = params.get('item');
      var found = null;
      if (wantId) found = d.items.filter(function (it) { return it.id === wantId; })[0] || null;
      if (!found && wantItem) {
        found = d.items.filter(function (it) { return norm(it.model) === norm(wantItem); })[0] || null;
      }
      if (!found && wantItem) {
        found = d.items.filter(function (it) { return matches(it, wantItem); })[0] || null;
      }
      if (found) {
        sel.value = found.id;
        fillSelected(found);
      } else {
        fillSelected(null);
        if (wantItem) {
          var qty = document.getElementById('itemQty');
          if (qty) qty.value = wantItem + ' × ';
        }
      }

      sel.addEventListener('change', function () {
        var it = d.items.filter(function (x) { return x.id === sel.value; })[0] || null;
        var qty = document.getElementById('itemQty');
        if (qty) qty.dataset.touched = '';
        fillSelected(it);
      });
      var qtyEl = document.getElementById('itemQty');
      if (qtyEl) qtyEl.addEventListener('input', function () { qtyEl.dataset.touched = '1'; });

      form.addEventListener('submit', function (e) {
        e.preventDefault();
        if (!form.checkValidity()) { form.reportValidity(); return; }
        var v = function (id) { var el = document.getElementById(id); return el ? el.value.trim() : ''; };
        var reqType = document.getElementById('reqType');
        var reqLabel = reqType.options[reqType.selectedIndex].textContent;
        var lines = [];
        lines.push('[조달 품목 정보]');
        if (current) {
          lines.push('브랜드: ' + (current.placement === 'led' ? '삼아씨디에스 LED 안내전광판' : (current.brand === 'hk-audio' ? 'HK Audio' : current.brand === 'audiogrid' ? 'AudioGrid 전관방송' : '해은 (유한해은)')));
          lines.push('모델명: ' + current.model);
          lines.push('조달 등록 품명: ' + current.regName);
          lines.push('식별번호: ' + current.id);
          lines.push('조달 단가(2026-12-16 기준): ' + (priceVisible(current) ? fmtPrice(current.price) : '견적 시 안내(단가 비공개 설정)'));
          lines.push('조달 구분: ' + current.contractType);
          lines.push('계약종료: ' + current.contractEnd + ' / 인도조건: ' + current.incoterm);
          lines.push('계약자(제조·공급): ' + current.manufacturer);
        } else {
          lines.push('선택 품목 없음 (아래 품목·수량 참고)');
        }
        lines.push('');
        lines.push('[요청 내용]');
        lines.push('요청 구분: ' + reqLabel);
        lines.push('기관·학교명: ' + v('org'));
        lines.push('담당자(부서·직위·성명): ' + v('contact'));
        lines.push('연락처·이메일: ' + v('email'));
        if (v('noticeNo')) lines.push('사업명·공고번호: ' + v('noticeNo'));
        lines.push('품목·수량: ' + v('itemQty'));
        lines.push('설치(납품) 장소: ' + v('place'));
        lines.push('희망 납기·견적 회신 기한: ' + v('due'));
        if (v('memo')) { lines.push('추가 요청사항: ' + v('memo')); }
        var fileEl = document.getElementById('files');
        if (fileEl && fileEl.files && fileEl.files.length) {
          lines.push('첨부 파일(메일 앱에서 직접 첨부): ' + Array.prototype.map.call(fileEl.files, function (f) { return f.name; }).join(', '));
        }
        lines.push('');
        lines.push('(위 내용은 bid.ainsonic.com 견적 요청 양식에서 작성되었습니다.)');

        var subject = '[견적 요청] ' + (v('org') || '기관') + ' — ' + (current ? current.model : v('itemQty'));
        var body = lines.join('\n');
        var mailto = 'mailto:ainsonicav@gmail.com?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);

        status.hidden = false;
        status.className = 'form-status';
        status.innerHTML = '메일 앱이 열리면 내용을 확인한 뒤 <b>보내기</b>를 눌러 주세요. ' +
          '메일 앱이 열리지 않으면 아래 내용을 복사해 <a href="mailto:ainsonicav@gmail.com">ainsonicav@gmail.com</a> 으로 보내 주세요.';
        summary.hidden = false;
        summary.textContent = '받는 사람: ainsonicav@gmail.com\n제목: ' + subject + '\n\n' + body;
        if (copyBtn) {
          copyBtn.hidden = false;
          copyBtn.onclick = function () {
            if (navigator.clipboard && navigator.clipboard.writeText) {
              navigator.clipboard.writeText(summary.textContent).then(function () {
                copyBtn.textContent = '복사됨 ✓';
                setTimeout(function () { copyBtn.textContent = '내용 복사'; }, 2000);
              });
            }
          };
        }
        try { window.location.href = mailto; } catch (err) {}
      });
    }).catch(function () {
      status.hidden = false;
      status.className = 'form-status error';
      status.textContent = '품목 정보를 불러오지 못했습니다. 새로고침 후 다시 시도하시거나 이메일(ainsonicav@gmail.com)로 문의해 주세요.';
    });
  }

  /* ---------- 단가 공개 스위치 반영 ---------- */
  function initPriceFlags() {
    loadData().then(function () { applyPriceFlags(); }).catch(function () {});
  }

  /* ---------- 좁은 화면에서 가로 스크롤 표 안내 ---------- */
  function updateScrollHints() {
    document.querySelectorAll('.scroll-hint').forEach(function (p) {
      var w = p.nextElementSibling;
      if (!w || !w.classList.contains('table-wrap')) return;
      p.style.display = (w.scrollWidth > w.clientWidth + 2) ? '' : 'none';
    });
  }

  function initScrollHints() {
    document.querySelectorAll('.table-wrap').forEach(function (w) {
      if (w.querySelector('table.cards')) return; // 카드형 표는 스크롤 없음
      if (w.previousElementSibling && w.previousElementSibling.classList.contains('scroll-hint')) return;
      var p = document.createElement('p');
      p.className = 'scroll-hint';
      p.textContent = '표를 좌우로 밀어 전체 열을 볼 수 있습니다.';
      w.parentNode.insertBefore(p, w);
    });
    updateScrollHints();
    window.addEventListener('resize', debounce(updateScrollHints, 150));
    window.addEventListener('load', updateScrollHints);
    setTimeout(updateScrollHints, 400);
  }

  /* ---------- 초기화 ---------- */
  document.addEventListener('DOMContentLoaded', function () {
    initMenu();
    initTabs();
    initFill();
    initHomeSearch();
    initProductsList();
    initQuote();
    initPriceFlags();
    initScrollHints();
  });
})();
