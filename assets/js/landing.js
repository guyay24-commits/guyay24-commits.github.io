(() => {
  const R = document.documentElement;
  const calm =
    matchMedia('(prefers-reduced-motion: reduce)').matches ||
    !('IntersectionObserver' in window);
  const A = (q, root = document) => [...root.querySelectorAll(q)];

  const codeLines = Array.isArray(window.__HERO_CODE_LINES__)
    ? window.__HERO_CODE_LINES__
    : [];
  const postsData = Array.isArray(window.__POSTS_DATA__) ? window.__POSTS_DATA__ : [];
  const projectsData = Array.isArray(window.__PROJECTS_DATA__) ? window.__PROJECTS_DATA__ : [];
  const vcardData = window.__VCARD_DATA__ || {};

  const escHtml = (s) =>
    String(s ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');

  if (!calm) {
    R.classList.add('js');

    // Hero headline word settle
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

    // Scroll-scrubbed About sentence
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

    // Progressive scroll reveals (fast & generous margin so cards never look blank on anchor jump)
    A(
      '.ab>div>p,.ab dl div,.lk li,.ai-row,h2,.ca>div:not(.vi)>*,.ca .vi,.mo li,.cert-item,#contact p,#contact .email-row'
    ).forEach((e) => {
      e.classList.add('up');
      const idx = [...e.parentNode.children].indexOf(e);
      e.style.setProperty('--d', Math.min(idx, 4));
    });

    const io = new IntersectionObserver(
      (es) =>
        es.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add('in');
            io.unobserve(e.target);
          }
        }),
      { rootMargin: '120px 0px 120px 0px' }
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

    // Pause hero rosettes when offscreen
    const hero = document.querySelector('.hero');
    let vis = true;
    if (hero) {
      new IntersectionObserver((e) => {
        vis = e[0].isIntersecting;
        hero.classList.toggle('off', !vis);
      }).observe(hero);
    }

    // Background authentic CLI typing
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

  // Code lines on phones: put the first three in the empty gaps (above the eyebrow, under the buttons,
  // between the stats and the note). Desktop keeps the positions written in the page.
  {
    const cdLines = A('.cd div');
    const heroEl = document.querySelector('.hero');
    const mqMob = matchMedia('(max-width: 900px)');
    cdLines.forEach((d) => (d.dataset.pos = d.getAttribute('style') || ''));
    const placeCode = () => {
      if (!heroEl || !cdLines.length) return;
      if (!mqMob.matches) {
        cdLines.forEach((d) => {
          d.style.left = '';
          d.style.top = '';
          const m = d.dataset.pos;
          const L = /left:\s*([^;]+)/.exec(m);
          const T = /top:\s*([^;]+)/.exec(m);
          if (L) d.style.left = L[1];
          if (T) d.style.top = T[1];
        });
        return;
      }
      const h = heroEl.getBoundingClientRect();
      const y = (q, side) => {
        const e = heroEl.querySelector(q);
        if (!e) return null;
        const r = e.getBoundingClientRect();
        return (side === 'top' ? r.top : r.bottom) - h.top;
      };
      const gap = (a, b) => (a == null || b == null ? null : (a + b) / 2 - 6);
      const slots = [
        gap(y('.bs', 'bottom'), y('.bot', 'top')),
        gap(y('.st', 'bottom'), y('.sk', 'top')),
        y('.k', 'top') == null ? null : y('.k', 'top') - 22,
      ];
      cdLines.slice(0, 3).forEach((d, i) => {
        if (slots[i] == null) return;
        d.style.left = '20px';
        d.style.top = Math.round(slots[i]) + 'px';
      });
    };
    placeCode();
    addEventListener('resize', placeCode);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(placeCode);
  }

  // Stats counter + GA Gem reveal
  const gw = document.querySelector('.gw');
  if (!calm) {
    const st = document.querySelector('.st');
    if (st) {
      [...st.children].forEach((e, i) => e.style.setProperty('--n', i));
      const cnt = (dt, i) => {
        const numEl = dt.querySelector('.num') || dt;
        const raw = numEl.textContent.trim();
        const dm = raw.match(/^(\d{2})\/(\d{2})\/(\d{2})$/);
        if (dm) {
          // A date counts up part by part (dd/mm/yy), each part zero-padded
          const parts = dm.slice(1).map(Number);
          const t0d = performance.now() + i * 80;
          const fd = (n) => {
            const p = Math.max(0, Math.min(1, (n - t0d) / 1100));
            const k = 1 - (1 - p) ** 3;
            numEl.textContent = parts.map((v) => String(Math.round(v * k)).padStart(2, '0')).join('/');
            if (p < 1) requestAnimationFrame(fd);
          };
          requestAnimationFrame(fd);
          return;
        }
        if (!/^\d+$/.test(raw)) return;
        const m = numEl.textContent.match(/(\d+)/);
        if (!m) return;
        const to = +m[1];
        const fr = to ? 0 : 9;
        const t0 = performance.now() + i * 80;
        const T = 1100;
        const f = (n) => {
          const p = Math.max(0, Math.min(1, (n - t0) / T));
          const k = 1 - (1 - p) ** 3;
          numEl.textContent = String(Math.round(fr + (to - fr) * k));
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
            }, 300);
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
      else turn(); // the seal has no draw-in facets: it turns with the scroll from the start
      const o = new IntersectionObserver(
        (e) => {
          if (e[0].isIntersecting) {
            o.disconnect();
            gw.classList.add('go');
          }
        },
        { threshold: 0.4 }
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
    if (!NV) return;
    NV.classList.toggle('top', scrollY < 24);
    if (!PL || !navLinks.length) return;
    let current = -1;
    sections.forEach((sec, i) => {
      if (sec && sec.getBoundingClientRect().top < innerHeight * 0.45) current = i;
    });
    if (scrollY > 50 && scrollY + innerHeight > R.scrollHeight - 6) {
      current = navLinks.length - 1;
    }
    navLinks.forEach((a, i) => a.classList.toggle('on', i === current));
    A('.mob-links a').forEach((a, i) => a.classList.toggle('on', i === current));
    const active = navLinks[current];
    if (active && active.offsetWidth > 0) {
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

  // Mobile Navigation Drawer
  const menuBtn = document.getElementById('menu-btn');
  const mobDrawer = document.getElementById('mob-drawer');
  const setDrawer = (open) => {
    if (!mobDrawer || !menuBtn) return;
    mobDrawer.classList.toggle('open', open);
    mobDrawer.setAttribute('aria-hidden', open ? 'false' : 'true');
    menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    R.style.overflow = open ? 'hidden' : '';
    R.classList.toggle('menu-open', open);
    menuBtn.setAttribute('aria-label', open ? 'סגירת תפריט' : 'פתיחת תפריט');
  };
  if (menuBtn && mobDrawer) {
    menuBtn.onclick = () => setDrawer(!mobDrawer.classList.contains('open'));
    mobDrawer.onclick = (e) => {
      if (e.target === mobDrawer) setDrawer(false);
    };
    A('a', mobDrawer).forEach((a) => a.addEventListener('click', () => setDrawer(false)));
    addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && mobDrawer.classList.contains('open')) setDrawer(false);
    });
  }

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

  // Reusable Carousel Controller (used on page AND inside unified #rd modal)
  const initCarousel = (cr, startIndex = 0) => {
    const list = cr.querySelector('ul');
    const items = list ? [...list.children] : [];
    const counter = cr.querySelector('.cr-count');
    const prev = cr.querySelector('.cr-prev');
    const next = cr.querySelector('.cr-next');
    if (!list || !items.length || !counter || !prev || !next) return;

    let idx = 0;
    const total = items.length;
    const goTo = (i, instant = false) => {
      const target = items[Math.max(0, Math.min(total - 1, i))];
      const a = target.getBoundingClientRect();
      const b = list.getBoundingClientRect();
      list.scrollBy({
        left: a.left + a.width / 2 - b.left - b.width / 2,
        behavior: instant ? 'auto' : 'smooth',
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

    if (startIndex > 0) {
      requestAnimationFrame(() => {
        goTo(startIndex, true);
        update();
      });
    } else {
      update();
    }
  };

  A('#outputs .cr').forEach((cr) => initCarousel(cr));

  // Respect prefers-reduced-motion on autoplay preview videos
  if (calm) {
    A('.vid-stage video').forEach((v) => {
      v.removeAttribute('autoplay');
      v.pause();
    });
  }

  // Bidirectional Highlight Pulse (Output -> Project)
  const triggerHighlight = (id) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.remove('target-pulse');
    void el.offsetWidth;
    el.classList.add('target-pulse');
    setTimeout(() => el.classList.remove('target-pulse'), 1800);
  };

  A('[data-highlight-target]').forEach((link) => {
    link.addEventListener('click', () => {
      const targetId = link.dataset.highlightTarget;
      setTimeout(() => triggerHighlight(targetId), 350);
    });
  });

  // Outputs Filter Bar (with empty state when selecting an upcoming project)
  const emptyBox = document.getElementById('outputs-empty');
  const applyOutputFilter = (projectId) => {
    A('#outputs .filter-btn').forEach((btn) => {
      const active = btn.dataset.filter === projectId;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-checked', active ? 'true' : 'false');
    });
    let visibleCount = 0;
    A('#outputs article.ca').forEach((card) => {
      const match = projectId === 'all' || card.dataset.project === projectId;
      card.style.display = match ? '' : 'none';
      if (match) visibleCount++;
    });
    if (emptyBox) emptyBox.hidden = visibleCount > 0;
  };

  A('#outputs .filter-btn').forEach((btn) => {
    btn.addEventListener('click', () => applyOutputFilter(btn.dataset.filter || 'all'));
  });

  A('.js-jump-outputs').forEach((btn) => {
    btn.addEventListener('click', () => {
      const pid = btn.dataset.filterProject;
      if (pid && document.querySelector(`#outputs .filter-btn[data-filter="${pid}"]`)) {
        applyOutputFilter(pid);
      }
    });
  });

  // Helper to update URL query parameter without reloading (for LinkedIn direct modal links)
  const setModalQuery = (param, value, hash) => {
    try {
      const u = new URL(location.href);
      u.searchParams.delete('post');
      u.searchParams.delete('project');
      if (param && value) u.searchParams.set(param, value);
      u.hash = hash || u.hash;
      history.replaceState(null, '', u.pathname + u.search + u.hash);
    } catch (e) {}
  };

  const copyText = async (text) => {
    try {
      await navigator.clipboard.writeText(text);
    } catch (e) {
      const tmp = document.createElement('textarea');
      tmp.value = text;
      tmp.style.position = 'fixed';
      tmp.style.opacity = '0';
      document.body.appendChild(tmp);
      tmp.select();
      document.execCommand('copy');
      tmp.remove();
    }
  };

  // Unified Output Modal (#rd): 820px translucent floating sheet over visible landing page
  const rdDialog = document.getElementById('rd');
  let openOutputModal = () => {};
  if (rdDialog) {
    const iframe = rdDialog.querySelector('iframe');
    const rdHead = document.getElementById('rd-head');
    const rdTopActions = document.getElementById('rd-topbar-actions');
    const rdBack = document.getElementById('rd-back');
    const carouselStage = document.getElementById('rd-carousel-stage');
    const reportAnchor = document.getElementById('rd-report-anchor');
    const scrollBox = document.getElementById('rd-scroll');
    const closeBtn = document.getElementById('rx');
    let currentUrl = '';

    openOutputModal = (slug, startSlide = 0, syncUrl = true) => {
      const post = postsData.find((p) => p.slug === slug) || postsData[0];
      if (!post) return;
      const url = post.report_url || `${post.slug}/`;
      const title = post.title || 'הדוח המלא';
      const proj = projectsData.find((p) => p.id === post.project_id);
      const projName = proj ? proj.short_name || proj.title : 'מחקר';
      const year = post.year || String(post.date || '').slice(0, 4);
      // Clean Hero-backed LinkedIn link (opens modal right over the full Hero landing page!)
      const shareUrl = new URL(url, location.href).href; // /<slug>/ keeps the report preview on LinkedIn and opens this modal
      const slidesCount = Array.isArray(post.slides) ? post.slides.length : 0;

      try {
        localStorage.theme = R.dataset.theme === 'light' ? 'light' : 'dark';
      } catch (e) {}

      rdDialog.setAttribute('aria-label', title);

      // Populate sticky topbar utility buttons (always accessible while scrolling the report)
      if (rdTopActions) {
        const pdfHtml = post.carousel_pdf
          ? `<a class="modal-util-btn hide-xs" href="${escHtml(post.carousel_pdf)}">PDF</a>`
          : '';
        rdTopActions.innerHTML = `
          <button type="button" class="modal-util-btn" id="rd-copy-link">העתקת קישור</button>
          ${pdfHtml}
        `;
        const copyShareBtn = document.getElementById('rd-copy-link');
        if (copyShareBtn) {
          copyShareBtn.onclick = async () => {
            await copyText(shareUrl);
            copyShareBtn.textContent = 'הקישור הועתק ✓';
            setTimeout(() => {
              copyShareBtn.textContent = 'העתקת קישור';
            }, 2000);
          };
        }
      }

      if (rdHead) {
        const projHtml = proj
          ? `<a href="#proj-${escHtml(proj.id)}" id="rd-jump-proj">${escHtml(projName)} ↑</a>`
          : `<span>${escHtml(projName)}</span>`;
        const jumpTabs = slidesCount
          ? `<div class="modal-tabs">
              <button type="button" class="modal-tab active" id="tab-carousel">קרוסלה (${slidesCount} שקפים)</button>
              <button type="button" class="modal-tab" id="tab-report">הניתוח המלא ↓</button>
            </div>`
          : '';
        rdHead.innerHTML = `
          <div class="modal-eyebrow">
            ${projHtml}
            <span>/</span>
            <span>${escHtml(year)}</span>
          </div>
          <h2>${escHtml(title)}</h2>
          <p class="modal-lead">${escHtml(post.summary || post.finding || '')}</p>
          ${jumpTabs}
        `;

        const jumpProj = document.getElementById('rd-jump-proj');
        if (jumpProj && proj) {
          jumpProj.onclick = () => {
            rdDialog.close();
            setTimeout(() => triggerHighlight(`proj-${proj.id}`), 350);
          };
        }

        const tabCar = document.getElementById('tab-carousel');
        const tabRep = document.getElementById('tab-report');
        if (tabCar && tabRep && scrollBox && reportAnchor) {
          tabCar.onclick = () => {
            scrollBox.scrollTo({ top: 0, behavior: 'smooth' });
            tabCar.classList.add('active');
            tabRep.classList.remove('active');
          };
          tabRep.onclick = () => {
            const top = reportAnchor.offsetTop - 12;
            scrollBox.scrollTo({ top, behavior: 'smooth' });
            tabRep.classList.add('active');
            tabCar.classList.remove('active');
          };
          scrollBox.onscroll = () => {
            const inReport = scrollBox.scrollTop >= reportAnchor.offsetTop - 90;
            tabRep.classList.toggle('active', inReport);
            tabCar.classList.toggle('active', !inReport);
          };
        }
      }

      // Render crisp centered single-slide gallery carousel inside modal
      if (carouselStage) {
        if (post.format === 'carousel' && slidesCount) {
          const slidesHtml = post.slides
            .map(
              (sl, i) =>
                `<li><img src="${escHtml(sl.src)}" width="${sl.width || 864}" height="${
                  sl.height || 1080
                }" alt="${escHtml(sl.alt || `שקף ${i + 1} מתוך ${slidesCount}`)}"></li>`
            )
            .join('');
          carouselStage.innerHTML = `
            <div class="modal-cr">
              <ul tabindex="0" aria-label="הקרוסלה, ${slidesCount} שקפים">${slidesHtml}</ul>
              <button type="button" class="cr-arrow cr-prev" aria-label="לשקף הקודם">‹</button>
              <button type="button" class="cr-arrow cr-next" aria-label="לשקף הבא">›</button>
              <span class="cr-pill cr-count" aria-live="polite">1 / ${slidesCount}</span>
            </div>`;
          carouselStage.style.display = '';
        } else if (post.image && post.image.src) {
          carouselStage.innerHTML = `<div class="vi single-img"><img src="${escHtml(
            post.image.src
          )}" alt="${escHtml(post.image.alt || post.title)}"></div>`;
          carouselStage.style.display = '';
        } else {
          carouselStage.innerHTML = '';
          carouselStage.style.display = 'none';
        }
      }

      if (currentUrl !== url) {
        currentUrl = url;
        iframe.style.height = '960px';
        iframe.src = url;
      } else {
        try {
          iframe.contentDocument.documentElement.dataset.theme =
            R.dataset.theme === 'light' ? 'light' : 'dark';
        } catch (e) {}
      }

      if (syncUrl) setModalQuery('post', post.slug, location.hash || '');
      rdDialog.showModal();
      R.style.overflow = 'hidden';
      if (scrollBox) {
        scrollBox.scrollTop = 0;
        scrollBox.focus({ preventScroll: true });
      }

      const modalCr = carouselStage ? carouselStage.querySelector('.modal-cr') : null;
      if (modalCr) initCarousel(modalCr, startSlide);
    };

    A('.js-open-report').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        openOutputModal(btn.dataset.postSlug, Number(btn.dataset.slideIndex || 0), true);
      });
    });

    rdDialog.onclose = () => {
      R.style.overflow = '';
      setModalQuery(null, null, location.hash || '');
    };
    if (closeBtn) closeBtn.onclick = () => rdDialog.close();
    if (rdBack) rdBack.onclick = () => rdDialog.close();
    rdDialog.onclick = (e) => {
      if (e.target === rdDialog) rdDialog.close();
    };
    // Tell the report iframe which slice of it is visible, so its charts animate when they scroll into view
    let vpRaf = 0;
    const sendVp = () => {
      vpRaf = 0;
      if (!rdDialog.open || !iframe.contentWindow || !scrollBox) return;
      const sb = scrollBox.getBoundingClientRect();
      const ir = iframe.getBoundingClientRect();
      try {
        iframe.contentWindow.postMessage({ type: 'vp', top: sb.top - ir.top, bottom: sb.bottom - ir.top }, '*');
      } catch (err) {}
    };
    const queueVp = () => {
      if (!vpRaf) vpRaf = requestAnimationFrame(sendVp);
    };
    if (scrollBox) scrollBox.addEventListener('scroll', queueVp, { passive: true });
    addEventListener('resize', queueVp);
    iframe.addEventListener('load', queueVp);

    addEventListener('message', (e) => {
      if (e.data && e.data.type === 'vpReq') queueVp();
      if (e.data === 'close') rdDialog.close();
      if (e.data && e.data.type === 'reportHeight' && typeof e.data.height === 'number') {
        iframe.style.height = Math.max(600, Math.ceil(e.data.height)) + 'px';
        queueVp();
      }
    });
  }

  // Unified Project Case Study Modal (#cm — Gilad-style Hero Video + Full Narrative)
  const cmDialog = document.getElementById('cm');
  let openCaseModal = () => {};
  if (cmDialog) {
    const cmBody = document.getElementById('cm-body');
    const cmTopActions = document.getElementById('cm-topbar-actions');
    const cmBack = document.getElementById('cm-back');
    const cmClose = document.getElementById('cx-modal');
    let sourcePreviewVideo = null;
    let activeModalVideo = null;

    openCaseModal = (projectId, syncUrl = true) => {
      const proj = projectsData.find((p) => p.id === projectId);
      if (!proj || !cmBody) return;
      const cs = proj.case_study || {};
      const tagsHtml = (proj.tags || []).map((t) => `<li>${escHtml(t)}</li>`).join('');
      const relatedPosts = postsData.filter((p) => p.project_id === proj.id);
      const hasVideo = proj.media && proj.media.type === 'video' && proj.media.src;
      const shareUrl = `${location.origin}${location.pathname}?project=${encodeURIComponent(proj.id)}`;

      // Pause inline card preview and carry its timestamp seamlessly into the modal video
      const cardEl = document.getElementById(`proj-${proj.id}`);
      sourcePreviewVideo = hasVideo && cardEl ? cardEl.querySelector('.vid-stage video') : null;
      const startTime =
        sourcePreviewVideo && Number.isFinite(sourcePreviewVideo.currentTime)
          ? sourcePreviewVideo.currentTime
          : 0;
      if (sourcePreviewVideo) sourcePreviewVideo.pause();

      // Sticky topbar metadata + direct share link button
      if (cmTopActions) {
        cmTopActions.innerHTML = `
          <span class="modal-topbar-meta"><bdi dir="rtl">${escHtml(proj.status ? proj.status + ' · ' + proj.category : proj.category)}</bdi><span>·</span><bdi dir="ltr">${escHtml(proj.year)}</bdi></span>
          <button type="button" class="modal-util-btn" id="cm-copy-link">העתקת קישור</button>
        `;
        const copyProjBtn = document.getElementById('cm-copy-link');
        if (copyProjBtn) {
          copyProjBtn.onclick = async () => {
            await copyText(shareUrl);
            copyProjBtn.textContent = 'הקישור הועתק ✓';
            setTimeout(() => {
              copyProjBtn.textContent = 'העתקת קישור';
            }, 2000);
          };
        }
      }

      const videoHtml = hasVideo
        ? `<div class="cm-video-wrap">
            <video id="cm-video" controls muted loop playsinline preload="metadata" ${
              proj.media.poster ? `poster="${escHtml(proj.media.poster)}"` : ''
            }>
              <source src="${escHtml(proj.media.src)}" type="video/mp4">
            </video>
          </div>`
        : '';

      const highlightsHtml =
        Array.isArray(cs.highlights) && cs.highlights.length
          ? `<div class="cm-highlights">${cs.highlights
              .map(
                (hl) => `
              <div class="cm-hl">
                <div class="cm-hl-top">
                  <span class="cm-hl-num">${escHtml(hl.num || '')}</span>
                  <strong>${escHtml(hl.title || '')}</strong>
                </div>
                <p>${escHtml(hl.desc || '')}</p>
              </div>`
              )
              .join('')}</div>`
          : '';

      const stagesHtml =
        Array.isArray(cs.stages) && cs.stages.length
          ? `<ol class="cm-stages">${cs.stages
              .map(
                (st) => `
              <li class="cm-st">
                <div class="cm-st-head">
                  <span class="cm-hl-num">${escHtml(st.num || '')}</span>
                  <strong>${escHtml(st.name || '')}</strong>
                  ${st.skill ? `<code dir="ltr">${escHtml(st.skill)}</code>` : ''}
                </div>
                <p>${escHtml(st.how || '')}</p>
                ${
                  Array.isArray(st.principles) && st.principles.length
                    ? `<ul class="cm-st-pr">${st.principles.map((x) => `<li>${escHtml(x)}</li>`).join('')}</ul>`
                    : ''
                }
                ${st.output ? `<span class="cm-st-out">תוצר: <bdi dir="ltr">${escHtml(st.output)}</bdi></span>` : ''}
              </li>`
              )
              .join('')}</ol>`
          : '';
      const rulesHtml =
        Array.isArray(cs.rules) && cs.rules.length
          ? `<ul class="cm-rules">${cs.rules.map((x) => `<li>${escHtml(x)}</li>`).join('')}</ul>`
          : '';

      const blocks = [
        { label: 'הבעיה', text: cs.problem || proj.problem, accent: false, extra: '' },
        { label: 'מה בניתי', text: cs.built || proj.summary, accent: false, extra: highlightsHtml },
        { label: 'איך זה עובד, שלב אחר שלב', text: '', accent: false, extra: stagesHtml },
        { label: 'החוקים שכל השלבים מצייתים להם', text: '', accent: false, extra: rulesHtml },
        { label: 'התוצאה', text: cs.result || proj.result, accent: true, extra: '' },
        { label: 'הפרט המעניין', text: cs.detail, accent: false, extra: '' },
      ]
        .filter((b) => b.text || b.extra)
        .map(
          (b) =>
            `<div class="cm-block${b.accent ? ' accent-side' : ''}"><h4>${b.label}</h4>${
              b.text ? `<p>${escHtml(b.text)}</p>` : ''
            }${b.extra}</div>`
        )
        .join('');

      const relatedBtn = relatedPosts.length
        ? `<div class="card-actions"><a class="bt p bt-sm" href="#outputs" id="cm-go-outputs">לתוצרים מהמערכת (${relatedPosts.length}) ↓</a></div>`
        : '';

      cmDialog.setAttribute('aria-label', proj.title);
      cmBody.innerHTML = `
        <div class="modal-head">
          <div class="modal-eyebrow">
            <span>${escHtml(proj.status ? proj.status + ' · ' + proj.category : proj.category)}</span>
            <span>/</span>
            <span>${escHtml(proj.year)}</span>
          </div>
          <h2>${escHtml(proj.title)}</h2>
          <p class="modal-lead">${escHtml(proj.summary)}</p>
        </div>
        ${videoHtml}
        <div class="cm-grid">${blocks}</div>
        ${tagsHtml ? `<ul class="tg">${tagsHtml}</ul>` : ''}
        ${relatedBtn}
      `;

      const goOut = document.getElementById('cm-go-outputs');
      if (goOut) {
        goOut.onclick = () => {
          cmDialog.close();
          if (document.querySelector(`#outputs .filter-btn[data-filter="${proj.id}"]`)) {
            applyOutputFilter(proj.id);
          }
        };
      }

      if (syncUrl) setModalQuery('project', proj.id, location.hash || '');
      cmDialog.showModal();
      R.style.overflow = 'hidden';
      cmBody.scrollTop = 0;
      cmBody.focus({ preventScroll: true });

      activeModalVideo = document.getElementById('cm-video');
      if (activeModalVideo) {
        const playFromTime = () => {
          try {
            if (startTime > 0 && activeModalVideo.duration && startTime < activeModalVideo.duration - 0.5) {
              activeModalVideo.currentTime = startTime;
            }
          } catch (e) {}
          if (!calm) activeModalVideo.play().catch(() => {});
        };
        if (activeModalVideo.readyState >= 1) {
          playFromTime();
        } else {
          activeModalVideo.addEventListener('loadedmetadata', playFromTime, { once: true });
        }
      }
    };

    A('.js-open-case').forEach((el) => {
      const trigger = (e) => {
        e.preventDefault();
        openCaseModal(el.dataset.projectId, true);
      };
      el.addEventListener('click', trigger);
      if (el.tagName !== 'BUTTON') {
        el.addEventListener('keydown', (e) => {
          if (e.key === 'Enter' || e.key === ' ') trigger(e);
        });
      }
    });

    cmDialog.onclose = () => {
      R.style.overflow = '';
      if (activeModalVideo) {
        activeModalVideo.pause();
        if (sourcePreviewVideo && !calm) {
          try {
            if (Number.isFinite(activeModalVideo.currentTime)) {
              sourcePreviewVideo.currentTime = activeModalVideo.currentTime;
            }
          } catch (e) {}
          sourcePreviewVideo.play().catch(() => {});
        }
      }
      activeModalVideo = null;
      sourcePreviewVideo = null;
      setModalQuery(null, null, location.hash || '');
    };
    if (cmClose) cmClose.onclick = () => cmDialog.close();
    if (cmBack) cmBack.onclick = () => cmDialog.close();
    cmDialog.onclick = (e) => {
      if (e.target === cmDialog) cmDialog.close();
    };
  }

  // Deep-link auto-open (?post=2026 keeps Hero glowing behind the modal unless #outputs is explicitly in hash!)
  try {
    const params = new URLSearchParams(location.search);
    const deepPost = params.get('post');
    const deepProject = params.get('project');
    if (deepPost && postsData.some((p) => p.slug === deepPost)) {
      if (location.hash === '#outputs') {
        const target = document.getElementById('outputs');
        if (target) target.scrollIntoView({ behavior: 'auto' });
      }
      requestAnimationFrame(() => openOutputModal(deepPost, 0, false));
    } else if (deepProject && projectsData.some((p) => p.id === deepProject)) {
      if (location.hash === '#projects') {
        const target = document.getElementById('projects');
        if (target) target.scrollIntoView({ behavior: 'auto' });
      }
      requestAnimationFrame(() => openCaseModal(deepProject, false));
    }
  } catch (e) {}

  // Copy Email Button
  const copyBtn = document.getElementById('copy-email');
  if (copyBtn) {
    const labelSpan = copyBtn.querySelector('span');
    copyBtn.onclick = async () => {
      const email = copyBtn.dataset.email || '';
      if (!email) return;
      await copyText(email);
      copyBtn.classList.add('copied');
      if (labelSpan) labelSpan.textContent = 'הועתק ✓';
      setTimeout(() => {
        copyBtn.classList.remove('copied');
        if (labelSpan) labelSpan.textContent = 'העתקה';
      }, 2000);
    };
  }

  // Save Contact vCard (.vcf) Generator
  const vcardBtn = document.getElementById('save-vcard');
  if (vcardBtn) {
    vcardBtn.onclick = () => {
      const lines = [
        'BEGIN:VCARD',
        'VERSION:3.0',
        `FN:${vcardData.fn || 'גיא עייש'}`,
        `N:${vcardData.last || 'עייש'};${vcardData.first || 'גיא'};;;`,
        vcardData.org ? `ORG:${vcardData.org}` : '',
        vcardData.title ? `TITLE:${vcardData.title}` : '',
        vcardData.email ? `EMAIL;TYPE=INTERNET:${vcardData.email}` : '',
        vcardData.phone ? `TEL;TYPE=CELL:${vcardData.phone}` : '',
        vcardData.url ? `URL:${vcardData.url}` : '',
        vcardData.linkedin ? `X-SOCIALPROFILE;TYPE=linkedin:${vcardData.linkedin}` : '',
        vcardData.note ? `NOTE:${vcardData.note}` : '',
        'END:VCARD',
      ]
        .filter(Boolean)
        .join('\r\n');

      const blob = new Blob([lines], { type: 'text/vcard;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'guy-ayash.vcf';
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    };
  }
})();
