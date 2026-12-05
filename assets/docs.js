'use strict';
(() => {
  const {t, format} = window.UTM_I18N;
  const search = document.getElementById('docs-search');
  const backend = document.getElementById('docs-backend');
  const guides = [...document.querySelectorAll('[data-guide]')];
  const toc = [...document.querySelectorAll('[data-toc]')];
  const normalize = value => value.normalize('NFKC').toLowerCase().trim();
  const initial = new URLSearchParams(location.search).get('backend');
  if (['qemu', 'apple'].includes(initial)) backend.value = initial;
  function render() {
    const terms = normalize(search.value).split(/\s+/).filter(Boolean);
    let count = 0;
    guides.forEach(guide => {
      const matches = (backend.value === 'all' || guide.dataset.backends.split(' ').includes(backend.value)) && terms.every(term => normalize(guide.dataset.search).includes(term));
      guide.hidden = !matches;
      if (matches) count++;
      toc.filter(link => link.dataset.toc === guide.id).forEach(link => { link.hidden = !matches; });
    });
    document.getElementById('docs-result').textContent = count === 1 ? t('找到 1 篇教程') : format('找到 {count} 篇教程', {count});
    document.getElementById('docs-empty').hidden = count !== 0;
  }
  function followHash() {
    const id = location.hash.slice(1);
    const guide = guides.find(item => item.id === id);
    if (guide?.hidden) { search.value = ''; backend.value = 'all'; backend.dispatchEvent(new Event('change')); }
    toc.forEach(link => {
      if (link.dataset.toc === id) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }
  document.getElementById('docs-filters').addEventListener('submit', event => event.preventDefault());
  search.addEventListener('input', render);
  backend.addEventListener('change', () => {
    const url = new URL(location.href);
    if (backend.value === 'all') url.searchParams.delete('backend');
    else url.searchParams.set('backend', backend.value);
    history.replaceState(null, '', url);
    render();
  });
  document.getElementById('docs-reset').addEventListener('click', () => {
    search.value = ''; backend.value = 'all'; backend.dispatchEvent(new Event('change')); search.focus();
  });
  document.addEventListener('utm:languagechange', () => {
    document.querySelectorAll('.docs-copy-status').forEach(node => { node.textContent = ''; });
    render();
  });
  document.querySelectorAll('[data-copy-guide]').forEach(button => button.addEventListener('click', async () => {
    const url = new URL(location.href);
    url.hash = button.dataset.copyGuide;
    url.searchParams.set('lang', window.UTM_I18N.language);
    const feedback = button.nextElementSibling;
    try { await navigator.clipboard.writeText(url.href); feedback.textContent = t('已复制本节链接'); }
    catch { feedback.textContent = t('请复制地址：') + url.href; }
  }));
  window.addEventListener('hashchange', followHash);
  document.getElementById('docs-toc').open = !window.matchMedia('(max-width:900px)').matches;
  render(); followHash();
})();
