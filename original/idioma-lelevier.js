(() => {
  const selector = document.querySelector('.language-flags');
  if (!selector) return;
  const links = [...selector.querySelectorAll('a[lang]')];
  const current = document.documentElement.lang.split('-')[0];
  function read(type, key) { try { return window[type].getItem(key); } catch { return null; } }
  function save(type, key, value) { try { window[type].setItem(key, value); } catch {} }
  let chosen = false;
  for (const link of links) {
    link.href += location.search + location.hash;
    link.addEventListener('click', () => {
      chosen = true;
      save('localStorage', 'lelevier-language', link.lang);
    });
  }
  async function select() {
    let language = read('localStorage', 'lelevier-language') || read('sessionStorage', 'lelevier-region-language');
    if (!language) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 1500);
      try {
        const response = await fetch('https://api.country.is/', {signal:controller.signal, credentials:'omit', referrerPolicy:'no-referrer'});
        if (!response.ok) throw Error();
        const {country} = await response.json();
        if (!/^[A-Z]{2}$/.test(country)) throw Error();
        language = 'AR BO CL CO CR CU DO EC SV GQ GT HN MX NI PA PY PE PR ES UY VE'.split(' ').includes(country) ? 'es' : 'en';
      } catch {
        language = /^es\b/i.test(navigator.language) ? 'es' : 'en';
      } finally { clearTimeout(timer); }
      save('sessionStorage', 'lelevier-region-language', language);
    }
    const destination = links.find(link => link.lang === language);
    if (!chosen && destination && language !== current) location.replace(destination.href);
  }
  select();
})();