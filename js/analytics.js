/* 방문 통계 · Google Analytics 4 (아인소닉 조달·공공, 2026-12-18 설치)
   본사이트(ainsonic.com)와 같은 측정 ID를 써서 합산 순방문자를 중복 없이 세고,
   사이트 구분은 GA4 호스트명(bid.ainsonic.com) 차원으로 한다.
   수집 이벤트: page_view, contact_tel, contact_mail, contact_sms, contact_kakao, form_submit. */
(function () {
  var ID = 'G-TWR34XB3VB';
  window.dataLayer = window.dataLayer || [];
  if (typeof window.gtag !== 'function') {
    window.gtag = function () { window.dataLayer.push(arguments); };
  }
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
  document.head.appendChild(s);
  window.gtag('js', new Date());
  window.gtag('config', ID, { anonymize_ip: true });
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a') : null;
    if (!a) return;
    var href = a.getAttribute('href') || '';
    var label = (a.textContent || '').trim().slice(0, 40);
    if (href.indexOf('tel:') === 0) window.gtag('event', 'contact_tel', { label: label });
    else if (href.indexOf('mailto:') === 0) window.gtag('event', 'contact_mail', { label: label });
    else if (href.indexOf('sms:') === 0) window.gtag('event', 'contact_sms', { label: label });
    else if (a.hasAttribute('data-kakao')) window.gtag('event', 'contact_kakao', { label: label });
  });
  document.addEventListener('submit', function (e) {
    var f = e.target;
    if (!f || f.tagName !== 'FORM') return;
    window.gtag('event', 'form_submit', { form_id: f.id || '', form_name: f.getAttribute('name') || '' });
  }, true);
})();
