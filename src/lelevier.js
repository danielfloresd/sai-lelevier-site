/* Sai Lelevier — interactions & transitions */
(() => {
  const d = document, root = d.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const es = root.lang.startsWith('es');

  /* ---- header: solid on scroll, hide on scroll down ---- */
  const header = d.querySelector('.site-header');
  let lastY = scrollY, ticking = false;
  const onScroll = () => {
    const y = scrollY;
    if (header) {
      header.classList.toggle('is-solid', y > 40);
      header.classList.toggle('is-hidden', y > 300 && y > lastY + 4 && !root.classList.contains('nav-open'));
      if (y < lastY - 4) header.classList.remove('is-hidden');
    }
    lastY = y; ticking = false;
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();
  header?.addEventListener('focusin', () => header.classList.remove('is-hidden'));

  /* ---- mobile menu ---- */
  const menuBtn = d.querySelector('.menu-btn');
  menuBtn?.addEventListener('click', () => {
    const open = root.classList.toggle('nav-open');
    menuBtn.setAttribute('aria-expanded', open);
  });
  d.querySelectorAll('.site-nav a').forEach(a => a.addEventListener('click', () => {
    root.classList.remove('nav-open'); menuBtn?.setAttribute('aria-expanded', 'false');
  }));

  /* ---- split headings into words ---- */
  d.querySelectorAll('[data-split]').forEach(el => {
    let i = 0;
    const walk = node => [...node.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const frag = d.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(part => {
          if (!part) return;
          if (/^\s+$/.test(part)) { frag.append(part); return; }
          const w = d.createElement('span'); w.className = 'w';
          const s = d.createElement('span'); s.textContent = part; s.style.setProperty('--i', i++);
          w.append(s); frag.append(w);
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1 && n.tagName !== 'BR') walk(n);
    });
    walk(el); el.classList.add('split');
  });

  /* ---- scroll reveal ---- */
  d.querySelectorAll('[data-stagger]').forEach(p => [...p.children].forEach((c, i) => {
    if (!c.hasAttribute('data-reveal')) c.setAttribute('data-reveal', '');
    c.style.setProperty('--d', (i % 3) * 0.12 + 's');
  }));
  const revealEls = d.querySelectorAll('[data-reveal],[data-split],.series>div');
  if ('IntersectionObserver' in window && !reduce) {
    const io = new IntersectionObserver(entries => entries.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px', threshold: .08 });
    revealEls.forEach(el => io.observe(el));
  } else revealEls.forEach(el => el.classList.add('in'));

  /* ---- hero parallax ---- */
  const heroImg = d.querySelector('.hero-media img, .page-hero .bg img');
  if (heroImg && !reduce) {
    addEventListener('scroll', () => {
      const y = scrollY;
      if (y < innerHeight * 1.2) heroImg.style.translate = `0 ${y * 0.22}px`;
    }, { passive: true });
  }

  /* ---- page leave transition (fallback when View Transitions unsupported) ---- */
  if (!reduce && !('onpagereveal' in window)) {
    d.addEventListener('click', e => {
      const a = e.target.closest('a');
      if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || a.target === '_blank' || a.hasAttribute('download')) return;
      const url = new URL(a.href, location.href);
      if (url.origin !== location.origin || (url.pathname === location.pathname && url.hash)) return;
      e.preventDefault();
      d.body.classList.add('is-leaving');
      setTimeout(() => location.href = url.href, 340);
    });
    addEventListener('pageshow', e => { if (e.persisted) d.body.classList.remove('is-leaving'); });
  }

  /* ---- custom cursor over artworks ---- */
  const zoomables = '[data-zoom]';
  if (matchMedia('(hover:hover) and (pointer:fine)').matches && d.querySelector(zoomables)) {
    const c = d.createElement('div'); c.className = 'cursor'; c.textContent = es ? 'Ver' : 'View'; d.body.append(c);
    addEventListener('pointermove', e => { c.style.setProperty('--x', e.clientX + 'px'); c.style.setProperty('--y', e.clientY + 'px'); }, { passive: true });
    d.addEventListener('pointerover', e => c.classList.toggle('on', !!e.target.closest(zoomables)));
  }

  /* ---- lightbox ---- */
  const items = [...d.querySelectorAll(zoomables)];
  if (items.length) {
    const lb = d.createElement('div');
    lb.className = 'lightbox'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true');
    lb.setAttribute('aria-label', es ? 'Vista ampliada' : 'Enlarged view');
    const arrow = dir => `<svg viewBox="0 0 24 24"><path d="${dir < 0 ? 'M15 5l-7 7 7 7' : 'M9 5l7 7-7 7'}"/></svg>`;
    lb.innerHTML = `<div class="lb-top"><span class="lb-count"></span><button class="lb-btn lb-close" type="button" aria-label="${es ? 'Cerrar' : 'Close'}"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
      <div class="lb-stage"><img alt=""><button class="lb-btn lb-prev" type="button" aria-label="${es ? 'Anterior' : 'Previous'}">${arrow(-1)}</button><button class="lb-btn lb-next" type="button" aria-label="${es ? 'Siguiente' : 'Next'}">${arrow(1)}</button></div>
      <div class="lb-cap"><div class="t"></div><div class="m"></div></div>`;
    d.body.append(lb);
    const img = lb.querySelector('.lb-stage img'), t = lb.querySelector('.lb-cap .t'), m = lb.querySelector('.lb-cap .m'), count = lb.querySelector('.lb-count');
    let cur = 0, lastFocus = null;
    const srcOf = el => el.dataset.full || el.querySelector('img')?.currentSrc || el.querySelector('img')?.src;
    const fill = i => {
      const el = items[i];
      img.src = srcOf(el); img.alt = el.dataset.title || el.querySelector('img')?.alt || '';
      t.textContent = el.dataset.title || ''; m.textContent = el.dataset.meta || '';
      count.textContent = String(i + 1).padStart(2, '0') + ' / ' + String(items.length).padStart(2, '0');
    };
    const open = i => {
      cur = i; lastFocus = d.activeElement; fill(i);
      const thumb = items[i].querySelector('img');
      if (thumb && !reduce) {
        const r = thumb.getBoundingClientRect(), fly = thumb.cloneNode();
        fly.className = 'lb-fly'; fly.removeAttribute('loading');
        Object.assign(fly.style, { left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px' });
        d.body.append(fly); img.style.opacity = 0;
        requestAnimationFrame(() => {
          lb.classList.add('open');
          const go = () => {
            const target = img.getBoundingClientRect();
            const ratio = thumb.naturalWidth / thumb.naturalHeight || r.width / r.height;
            const stage = lb.querySelector('.lb-stage').getBoundingClientRect();
            let h = Math.min(innerHeight - 190, stage.height), w = h * ratio;
            if (w > stage.width - 24) { w = stage.width - 24; h = w / ratio; }
            const cx = target.width ? target.left + target.width / 2 : stage.left + stage.width / 2;
            const cy = target.height ? target.top + target.height / 2 : stage.top + stage.height / 2;
            Object.assign(fly.style, { left: cx - w / 2 + 'px', top: cy - h / 2 + 'px', width: w + 'px', height: h + 'px' });
            setTimeout(() => { img.style.opacity = ''; fly.style.opacity = 0; setTimeout(() => fly.remove(), 300); }, 620);
          };
          img.complete ? requestAnimationFrame(go) : (img.onload = () => { img.onload = null; go(); }, setTimeout(go, 250));
        });
      } else lb.classList.add('open');
      root.style.overflow = 'hidden';
      lb.querySelector('.lb-close').focus({ preventScroll: true });
    };
    const close = () => { lb.classList.remove('open'); root.style.overflow = ''; lastFocus?.focus?.({ preventScroll: true }); };
    const step = dir => {
      cur = (cur + dir + items.length) % items.length;
      if (reduce) return fill(cur);
      img.classList.add(dir > 0 ? 'swap-l' : 'swap-r');
      setTimeout(() => {
        fill(cur); img.classList.remove('swap-l', 'swap-r'); img.classList.add(dir > 0 ? 'swap-r' : 'swap-l');
        img.offsetWidth; img.classList.remove('swap-l', 'swap-r');
      }, 260);
    };
    items.forEach((el, i) => {
      el.tabIndex = 0; el.setAttribute('role', 'button');
      el.addEventListener('click', () => open(i));
      el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(i); } });
    });
    lb.querySelector('.lb-close').onclick = close;
    lb.querySelector('.lb-prev').onclick = () => step(-1);
    lb.querySelector('.lb-next').onclick = () => step(1);
    lb.addEventListener('click', e => { if (e.target === lb || e.target.classList.contains('lb-stage')) close(); });
    d.addEventListener('keydown', e => {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowRight') step(1);
      if (e.key === 'ArrowLeft') step(-1);
    });
    let sx = null;
    lb.addEventListener('touchstart', e => sx = e.touches[0].clientX, { passive: true });
    lb.addEventListener('touchend', e => { if (sx == null) return; const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1); sx = null; }, { passive: true });
  }

  /* ---- carousels (workshop cards) ---- */
  d.querySelectorAll('.omar-carousel').forEach(car => {
    const track = car.querySelector('.omar-track'), slides = [...track.children];
    const prev = car.querySelector('.omar-arrow.prev'), next = car.querySelector('.omar-arrow.next');
    [prev, next].forEach(b => b?.removeAttribute('onclick'));
    const dots = d.createElement('div'); dots.className = 'omar-dots';
    dots.innerHTML = slides.map(() => '<i></i>').join(''); car.append(dots);
    const idx = () => Math.round(track.scrollLeft / track.clientWidth);
    const update = () => {
      const i = idx();
      [...dots.children].forEach((x, j) => x.classList.toggle('on', j === i));
      if (prev) prev.disabled = i <= 0;
      if (next) next.disabled = i >= slides.length - 1;
    };
    prev?.addEventListener('click', () => track.scrollTo({ left: (idx() - 1) * track.clientWidth }));
    next?.addEventListener('click', () => track.scrollTo({ left: (idx() + 1) * track.clientWidth }));
    track.addEventListener('scroll', () => requestAnimationFrame(update), { passive: true });
    update();
  });

  /* ---- workshop catalog: filter + search ---- */
  const filters = d.querySelectorAll('.filter'), search = d.querySelector('#search');
  if (filters.length && search) {
    let selected = d.querySelector('.filter.active')?.dataset.filter || 'todos';
    const empty = d.querySelector('.empty');
    const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
    const apply = (animate = true) => {
      const q = norm(search.value.trim()); let total = 0;
      d.querySelectorAll('.group').forEach(g => {
        let n = 0;
        g.querySelectorAll('.work').forEach(w => {
          const ok = (selected === 'todos' || g.dataset.group === selected) && norm(w.dataset.search + ' ' + w.textContent).includes(q);
          const was = !w.classList.contains('hidden');
          w.classList.toggle('hidden', !ok);
          if (ok && animate && !reduce) { w.classList.remove('is-entering'); w.style.setProperty('--d', Math.min(n, 8) * 0.05 + 's'); void w.offsetWidth; w.classList.add('is-entering'); }
          if (ok) n++;
        });
        g.classList.toggle('hidden', !n); total += n;
      });
      empty?.classList.toggle('show', !total);
    };
    filters.forEach(f => f.addEventListener('click', () => {
      selected = f.dataset.filter;
      filters.forEach(x => { x.classList.toggle('active', x === f); x.setAttribute('aria-pressed', x === f); });
      apply();
    }));
    search.addEventListener('input', () => apply(false));
    apply(false);
  }

  /* ---- spotlight follow on cards ---- */
  d.addEventListener('pointermove', e => {
    const w = e.target.closest?.('.work'); if (!w) return;
    const r = w.getBoundingClientRect();
    w.style.setProperty('--mx', (e.clientX - r.left) + 'px'); w.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }, { passive: true });
})();
