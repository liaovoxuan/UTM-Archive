'use strict';
(() => {
  const dictionary = {...(window.UTM_TRANSLATIONS || {}), ...(window.UTM_DOC_TRANSLATIONS || {})};
  const storageKey = 'utm-archive-language';
  const supported = value => value === 'en' ? 'en' : 'zh';
  let language = 'zh';
  try { language = supported(localStorage.getItem(storageKey)); } catch { /* Storage may be disabled. */ }
  const requested = new URLSearchParams(location.search).get('lang');
  if (requested === 'en' || requested === 'zh') language = requested;
  const originals = [];
  const walker = document.createTreeWalker(document.documentElement, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (node.parentElement?.closest('script,style,noscript,#results,#detail-content,[data-language]')) continue;
    const source = node.nodeValue.trim();
    if (Object.hasOwn(dictionary, source)) originals.push({node, source, prefix: node.nodeValue.match(/^\s*/)[0], suffix: node.nodeValue.match(/\s*$/)[0]});
  }
  const attributes = [];
  document.querySelectorAll('[aria-label],[placeholder],meta[name="description"]').forEach(node => {
    ['aria-label', 'placeholder', 'content'].forEach(attribute => {
      const source = node.getAttribute(attribute);
      if (source && Object.hasOwn(dictionary, source)) attributes.push({node, attribute, source});
    });
  });
  const english = source => dictionary[source] ?? source;
  const t = source => language === 'en' ? english(source) : source;
  const format = (source, values) => t(source).replace(/\{(\w+)\}/g, (_, key) => values[key] ?? '');
  function apply() {
    document.documentElement.lang = language === 'en' ? 'en' : 'zh-CN';
    originals.forEach(({node, source, prefix, suffix}) => { node.nodeValue = prefix + t(source) + suffix; });
    attributes.forEach(({node, attribute, source}) => node.setAttribute(attribute, t(source)));
    document.querySelectorAll('[data-language]').forEach(select => { select.value = language; });
    const upload = document.getElementById('upload-config');
    if (upload) upload.href = 'https://github.com/liaovoxuan/UTM-Archive/issues/new?template=config-submission' + (language === 'en' ? '-en' : '') + '.yml';
    try { localStorage.setItem(storageKey, language); } catch { /* The current page still works without storage. */ }
  }
  function setLanguage(value) {
    language = supported(value);
    try { const url = new URL(location.href); url.searchParams.set('lang', language); history.replaceState(null, '', url); } catch { /* Local file previews may disallow history changes. */ }
    apply();
    document.dispatchEvent(new CustomEvent('utm:languagechange', {detail: {language}}));
  }
  window.UTM_I18N = {t, english, format, setLanguage, get language() { return language; }};
  document.querySelectorAll('[data-language]').forEach(select => select.addEventListener('change', () => setLanguage(select.value)));
  apply();
})();
