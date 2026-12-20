(() => {
  const R = document.documentElement;
  const calm =
    matchMedia('(prefers-reduced-motion: reduce)').matches ||
    !('IntersectionObserver' in window);
  const A = (q, root = document) => [...root.querySelectorAll(q)];

  const codeLines = Array.isArray(window.__HERO_CODE_LINES__)
    ? window.__HERO_CODE_LINES__
    : [];

  if (!calm) {
    R.classList.add('js');

    let k = 0;
    A('h1 span').forEach((sp) => {
      const wrapWords = (node, target) =>
        node.textContent.split(/( +)/).forEach((t) => {
          if (!t.trim()) {
            target.append(t);
            return;
          }
          const el = document.createElement('i');
          el.className = 'wd';
          el.style.cssText = 'font-style:normal;--i:' + k++;
          el.textContent = t;
          target.append(el);
        });
      const target = sp.querySelector('em') || sp;
      const clone = target.cloneNode(true);
      target.textContent = '';
      wrapWords(clone, target);
    });

    const big = document.querySelector('.big');
    if (big) {
      const ws = big.textContent.split(' ');
      big.textContent = '';
      ws.forEach((t) => {
        const b = document.createElement('b');
        b.textContent = t;
        big.append(b, ' ');
      });
    }

    const B = A('.big b');
    const V = A('.vi');

    A('.ab>div>p,.ab dl div,.lk li,h2,.ca>div:not(.vi)>*,.mo h3,.mo li,#contact p').forEach(
      (e) => {
        e.classList.add('up');
        const idx = [...e.parentNode.children].indexOf(e);
        e.style.setProperty('--d', Math.min(idx, 5));
      }
    );

    const io = new IntersectionObserver(
      (es) =>
        es.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add('in');
            io.unobserve(e.target);
          }
        }),
      { rootMargin: '0px 0px -8% 0px' }
    );
    A('.up').forEach((e) => io.observe(e));

    const cl = (v) => Math.max(0, Math.min(1, v));
    let queued = false;
    const go = () => {
      queued = false;
      const H = innerHeight;
      const y = scrollY;
      R.style.setProperty('--s', y);
      if (big && B.length) {
        const rect = big.getBoundingClientRect();
        const p = cl((H * 0.88 - rect.top) / (H * 0.42 + rect.height * 0.5)) * B.length;
        B.forEach((b, i) => b.style.setProperty('--o', cl(p - i)));
      }
      V.forEach((v) => {
        const t = v.parentNode.getBoundingClientRect().top;
        v.style.setProperty('--p', cl((H - t) / (H * 0.6)));
      });
    };
    const rq = () => {
      if (!queued) {
        queued = true;
        requestAnimationFrame(go);
      }
    };
    addEventListener('scroll', rq, { passive: true });
    addEventListener('resize', rq);
    go();

    const hero = document.querySelector('.hero');
    let vis = true;
    if (hero) {
      new IntersectionObserver((e) => {
        vis = e[0].isIntersecting;
        hero.classList.toggle('off', !vis);
      }).observe(hero);
    }

    const zz = (t) => new Promise((f) => setTimeout(f, t));
    A('.cd div').forEach(async (d, i) => {
      const cmds = codeLines[i];
      if (!cmds || !cmds.length) return;
      const t = d.lastChild;
      d.style.opacity = 0;
      await zz(700 + i * 1300);
      for (let n = 0; ; n++) {
        while (!vis || document.hidden) await zz(400);
        const x = cmds[n % cmds.length];
        t.textContent = '';
        t.className = 'ty';
        d.style.opacity = 1;
        for (let c = 1; c <= x.length; c++) {
          t.textContent = x.slice(0, c);
          await zz(70);
        }
        await zz(900);
        t.className = '';
        await zz(4200 + i * 500);
        d.style.opacity = 0;
        await zz(1100);
      }
    });
  } else {
    A('.cd span').forEach((e, i) => {
      if (codeLines[i] && codeLines[i][0]) e.textContent = codeLines[i][0];
    });
  }

  // Stats counter + GA Gem reveal
  const gw = document.querySelector('.gw');
  if (!calm) {
    const st = document.querySelector('.st');
    if (st) {
      [...st.children].forEach((e, i) => e.style.setProperty('--n', i));
      const cnt = (e, i) => {
        const t = e.querySelector('bdi') || e;
        const m = t.textContent.match(/(\d+)(.*)/);
        if (!m) return;
        const to = +m[1];
        const fr = to ? 0 : 9;
        const t0 = performance.now() + i * 80;
        const T = 1100;
        const f = (n) => {
          const p = Math.max(0, Math.min(1, (n - t0) / T));
          const k = 1 - (1 - p) ** 3;
          t.textContent = Math.round(fr + (to - fr) * k) + m[2];
          if (p < 1) requestAnimationFrame(f);
        };
        requestAnimationFrame(f);
      };
      const so = new IntersectionObserver(
        (e) => {
          if (e[0].isIntersecting) {
            so.disconnect();
            setTimeout(() => {
              st.classList.add('in');
              st.querySelectorAll('dt').forEach(cnt);
            }, 350);
          }
        },
        { threshold: 0.2 }
      );
      so.observe(st);
    }

    if (gw && gw.firstElementChild) {
      const gem = gw.firstElementChild;
      let to = 0;
      let x = 0;
      let run = false;
      const mv = () => {
        x += (to - x) * 0.09;
        if (Math.abs(to - x) < 0.02) {
          x = to;
          run = false;
        } else {
          requestAnimationFrame(mv);
        }
        gem.style.transform = `rotate(${x.toFixed(3)}deg)`;
      };
      const turn = () =>
        addEventListener(
          'scroll',
          () => {
            to = Math.max(-20, Math.min(0, (scrollY + innerHeight - R.scrollHeight) * 0.035));
            if (!run && to !== x) {
              run = true;
              requestAnimationFrame(mv);
            }
          },
          { passive: true }
        );

      ['.ax path', '.pt circle', '.ol', '.fc'].forEach((q) =>
        gw.querySelectorAll(q).forEach((e, i) => e.style.setProperty('--n', i))
      );
      const last = [...gw.querySelectorAll('.fc')].pop();
      if (last) last.addEventListener('transitionend', turn, { once: true });
      const o = new IntersectionObserver(
        (e) => {
          if (e[0].isIntersecting) {
            o.disconnect();
            gw.classList.add('go');
          }
        },
        { threshold: 0.45 }
      );
      o.observe(gw);
    }
  }

  // Floating Navigation Active Pill
  const navLinks = A('.ls a');
  const NV = document.querySelector('.nav');
  const PL = document.querySelector('.pl');
  const sections = navLinks.map((a) => document.querySelector(a.hash));

  const updateNav = () => {
    if (!NV || !PL) return;
    NV.classList.toggle('top', scrollY < 24);
    let current = -1;
    sections.forEach((sec, i) => {
      if (sec && sec.getBoundingClientRect().top < innerHeight * 0.45) current = i;
    });
    if (scrollY > 50 && scrollY + innerHeight > R.scrollHeight - 6) {
      current = navLinks.length - 1;
    }
    navLinks.forEach((a, i) => a.classList.toggle('on', i === current));
    const active = navLinks[current];
    if (active) {
      if (PL.style.opacity !== '1') PL.style.transition = 'opacity .3s';
      PL.style.width = active.offsetWidth + 'px';
      PL.style.transform = `translateX(${active.offsetLeft}px)`;
      if (PL.style.opacity !== '1') {
        PL.offsetWidth;
        PL.style.transition = '';
        PL.style.opacity = '1';
      }
    } else {
      PL.style.opacity = '0';
    }
  };
  addEventListener('scroll', updateNav, { passive: true });
  addEventListener('resize', updateNav);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(updateNav);
  updateNav();

  // Theme Toggle
  const themeBtn = document.getElementById('th');
  const syncThemeLabel = () => {
    if (!themeBtn) return;
    themeBtn.title = R.dataset.theme === 'light' ? 'מעבר למצב כהה' : 'מעבר למצב בהיר';
    themeBtn.setAttribute('aria-label', themeBtn.title);
  };
  syncThemeLabel();
  if (themeBtn) {
    themeBtn.onclick = () => {
      const toLight = R.dataset.theme !== 'light';
      R.dataset.theme = toLight ? 'light' : 'dark';
      try {
        localStorage.theme = toLight ? 'light' : 'dark';
      } catch (e) {}
      syncThemeLabel();
      const iframe = document.querySelector('#rd iframe');
      if (iframe && iframe.src) {
        try {
          iframe.contentDocument.documentElement.dataset.theme = R.dataset.theme;
        } catch (e) {}
      }
    };
  }

  // Multi-Post Carousel Viewers (supports any slide count per card)
  A('.cr').forEach((cr) => {
    const list = cr.querySelector('ul');
    const items = list ? [...list.children] : [];
    const counter = cr.querySelector('.cr-count');
    const prev = cr.querySelector('.cr-prev');
    const next = cr.querySelector('.cr-next');
    if (!list || !items.length || !counter || !prev || !next) return;

    let idx = 0;
    const total = items.length;
    const goTo = (i) => {
      const target = items[Math.max(0, Math.min(total - 1, i))];
      const a = target.getBoundingClientRect();
      const b = list.getBoundingClientRect();
      list.scrollBy({
        left: a.left + a.width / 2 - b.left - b.width / 2,
        behavior: 'smooth',
      });
    };
    const update = () => {
      const b = list.getBoundingClientRect();
      const center = b.left + b.width / 2;
      let minDist = 1e9;
      items.forEach((el, i) => {
        const a = el.getBoundingClientRect();
        const dist = Math.abs(a.left + a.width / 2 - center);
        if (dist < minDist) {
          minDist = dist;
          idx = i;
        }
      });
      counter.textContent = `${idx + 1} / ${total}`;
      prev.disabled = idx === 0;
      next.disabled = idx === total - 1;
    };

    list.addEventListener('scroll', update, { passive: true });
    update();
    prev.onclick = () => goTo(idx - 1);
    next.onclick = () => goTo(idx + 1);
    list.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft' && idx < total - 1) {
        e.preventDefault();
        goTo(idx + 1);
      }
      if (e.key === 'ArrowRight' && idx > 0) {
        e.preventDefault();
        goTo(idx - 1);
      }
    });
  });

  // Dynamic Report Modal Window (#rd)
  const dialog = document.getElementById('rd');
  if (dialog) {
    const iframe = dialog.querySelector('iframe');
    const modalTitle = dialog.querySelector('.rd-title');
    const modalLink = dialog.querySelector('.rd-link');
    const closeBtn = document.getElementById('rx');
    let currentUrl = '';

    A('.js-open-report').forEach((btn) => {
      btn.addEventListener('click', () => {
        const url = btn.dataset.reportUrl || '2026/';
        const title = btn.dataset.reportTitle || 'הדוח המלא';
        try {
          localStorage.theme = R.dataset.theme === 'light' ? 'light' : 'dark';
        } catch (e) {}

        dialog.setAttribute('aria-label', title);
        if (modalTitle) modalTitle.textContent = title;
        if (modalLink) modalLink.href = url;

        if (currentUrl !== url) {
          currentUrl = url;
          iframe.src = url;
        } else {
          try {
            iframe.contentDocument.documentElement.dataset.theme =
              R.dataset.theme === 'light' ? 'light' : 'dark';
          } catch (e) {}
        }

        dialog.showModal();
        R.style.overflow = 'hidden';
      });
    });

    dialog.onclose = () => {
      R.style.overflow = '';
    };
    if (closeBtn) closeBtn.onclick = () => dialog.close();
    dialog.onclick = (e) => {
      if (e.target === dialog) dialog.close();
    };
    addEventListener('message', (e) => {
      if (e.data === 'close') dialog.close();
    });
  }
})();
