(() => {
  // Language helper: never redirects (redirects hide pages from search engines).
  // Remembers the visitor's choice and, at most once per session, suggests the other language.
  const selector = document.querySelector('.language-flags');
  if (!selector) return;
  const links = [...selector.querySelectorAll('a[lang]')];
  const current = document.documentElement.lang.split('-')[0];
  const read = (t, k) => { try { return window[t].getItem(k); } catch { return null; } };
  const save = (t, k, v) => { try { window[t].setItem(k, v); } catch {} };
  for (const link of links) {
    link.href += location.hash;
    link.addEventListener('click', () => save('localStorage', 'lelevier-language', link.lang));
  }
  if (/bot|crawl|spider|slurp|lighthouse/i.test(navigator.userAgent)) return;
  const wanted = read('localStorage', 'lelevier-language') || (/^es\b/i.test(navigator.language) ? 'es' : 'en');
  if (wanted === current || read('sessionStorage', 'lelevier-lang-hint')) return;
  const target = links.find(l => l.lang === wanted);
  if (!target) return;
  save('sessionStorage', 'lelevier-lang-hint', '1');
  const bar = document.createElement('div');
  bar.setAttribute('role', 'region');
  bar.setAttribute('aria-label', wanted === 'es' ? 'Idioma' : 'Language');
  bar.style.cssText = 'position:fixed;left:50%;bottom:20px;z-index:80;transform:translate(-50%,20px);opacity:0;display:flex;align-items:center;gap:14px;max-width:calc(100% - 32px);padding:12px 14px 12px 20px;background:rgba(20,19,16,.92);border:1px solid rgba(201,169,110,.35);color:#f3efe7;font:14px/1.4 "DM Sans",system-ui,sans-serif;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);box-shadow:0 16px 40px rgba(0,0,0,.5);transition:opacity .6s,transform .6s cubic-bezier(.22,1,.36,1)';
  const go = document.createElement('a');
  go.href = target.href;
  go.lang = wanted;
  go.textContent = wanted === 'es' ? 'Ver esta página en español →' : 'View this page in English →';
  go.style.cssText = 'color:#e3cb9c;text-decoration:none;white-space:nowrap';
  go.addEventListener('click', () => save('localStorage', 'lelevier-language', wanted));
  const close = document.createElement('button');
  close.type = 'button';
  close.textContent = '×';
  close.setAttribute('aria-label', wanted === 'es' ? 'Cerrar' : 'Close');
  close.style.cssText = 'border:0;background:none;color:#a49d90;font-size:22px;line-height:1;cursor:pointer;padding:2px 6px';
  close.onclick = () => { bar.style.opacity = '0'; setTimeout(() => bar.remove(), 600); };
  bar.append(go, close);
  setTimeout(() => {
    document.body.append(bar);
    requestAnimationFrame(() => { bar.style.opacity = '1'; bar.style.transform = 'translate(-50%,0)'; });
  }, 1800);
})();