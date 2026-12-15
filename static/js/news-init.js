// news-init.js — News 페이지 초기화. 인라인 <script>에 있던 것을 외부로 뺐다: CSP가 인라인 스크립트를
// 해시로만 허용하는데(design/29 §7 T5), 이 코드는 템플릿 변수(기본 탭)를 품어 해시가 고정되지 않는다.
// 기본 탭은 이 스크립트 태그의 data-default-tab으로 받는다.
(function () {
  var me = document.currentScript;
  var defaultTab = me ? me.getAttribute("data-default-tab") : "";
  document.addEventListener("DOMContentLoaded", function () {
    if (window.TATabs) window.TATabs.init("news", defaultTab);
    // 탭 초기화 뒤에 걸어야 활성 패널 기준 빈 상태 판정이 맞는다(순서 의존)
    if (window.TANewsRadar) window.TANewsRadar.init();
  });
})();
