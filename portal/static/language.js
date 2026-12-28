(() => {
  const button = document.querySelector('#lang');
  const apply = lang => {
    document.documentElement.lang = lang;
    button.textContent = lang === 'en' ? '中文' : 'English';
    button.setAttribute('aria-label',lang === 'en' ? '切换到中文' : 'Switch to English');
    for (const link of document.querySelectorAll('[data-zh-link]')) {
      link.href = lang === 'zh' ? link.dataset.zhLink : link.dataset.enLink;
    }
  };
  apply(new URLSearchParams(location.search).get('lang') === 'zh' ? 'zh':'en');
  button.onclick = () => {
    const lang=document.documentElement.lang==='en'?'zh':'en';
    const u=new URL(location);u.searchParams.set('lang',lang);
    history.replaceState(null,'',u);
    apply(lang);
  };
})();
