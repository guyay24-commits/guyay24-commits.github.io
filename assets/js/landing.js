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

    // Progressive scroll reveals (.up & .reveal-clip)
    A(
      '.ab>div>p,.ab dl div,.lk li,.ai-row,h2,.ca>div:not(.vi)>*,.mo li,.cert-item,#contact p,#contact .email-row'
    ).forEach((e) => {
      e.classList.add('up');
      const idx = [...e.parentNode.children].indexOf(e);
      e.style.setProperty('--d', Math.min(idx, 5));
    });

    A('.ca .vi').forEach((v) => v.classList.add('reveal-clip'));

    const io = new IntersectionObserver(
      (es) =>
        es.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add('in');
            io.unobserve(e.target);
          }
        }),
      { rootMargin: '0px 0px -6% 0px' }
    );
    A('.up, .reveal-clip').forEach((e) => io.observe(e));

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

  // Stats counter + GA Gem reveal
  const gw = document.querySelector('.gw');
  if (!calm) {
    const st = document.querySelector('.st');
    if (st) {
      [...st.children].forEach((e, i) => e.style.setProperty('--n', i));
      const cnt = (dt, i) => {
        const numEl = dt.querySelector('.num') || dt;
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
  const mobClose = document.getElementById('mob-close');
  const setDrawer = (open) => {
    if (!mobDrawer || !menuBtn) return;
    mobDrawer.classList.toggle('open', open);
    mobDrawer.setAttribute('aria-hidden', open ? 'false' : 'true');
    menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    R.style.overflow = open ? 'hidden' : '';
  };
  if (menuBtn && mobDrawer) {
    menuBtn.onclick = () => setDrawer(!mobDrawer.classList.contains('open'));
    if (mobClose) mobClose.onclick = () => setDrawer(false);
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

  // Outputs Filter Bar (when multiple projects produce outputs)
  const applyOutputFilter = (projectId) => {
    A('#outputs .filter-btn').forEach((btn) => {
      const active = btn.dataset.filter === projectId;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-checked', active ? 'true' : 'false');
    });
    A('#outputs article.ca').forEach((card) => {
      const match = projectId === 'all' || card.dataset.project === projectId;
      card.style.display = match ? '' : 'none';
    });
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

  // Unified Output Modal (#rd): Carousel on top + Full Analysis Report right below
  const rdDialog = document.getElementById('rd');
  if (rdDialog) {
    const iframe = rdDialog.querySelector('iframe');
    const modalTitle = rdDialog.querySelector('.rd-title');
    const modalLink = rdDialog.querySelector('.rd-link');
    const carouselStage = document.getElementById('rd-carousel-stage');
    const scrollBox = document.getElementById('rd-scroll');
    const closeBtn = document.getElementById('rx');
    let currentUrl = '';

    const openOutputModal = (slug, startSlide = 0) => {
      const post = postsData.find((p) => p.slug === slug) || postsData[0];
      if (!post) return;
      const url = post.report_url || `${post.slug}/`;
      const title = post.report_modal_title || `הדוח המלא · ${post.short_title || post.title}`;

      try {
        localStorage.theme = R.dataset.theme === 'light' ? 'light' : 'dark';
      } catch (e) {}

      rdDialog.setAttribute('aria-label', title);
      if (modalTitle) modalTitle.textContent = title;
      if (modalLink) modalLink.href = url;

      // Render top carousel (or single image) inside modal stage
      if (carouselStage) {
        if (post.format === 'carousel' && Array.isArray(post.slides) && post.slides.length) {
          const total = post.slides.length;
          const slidesHtml = post.slides
            .map(
              (sl, i) =>
                `<li><div class="cr-slide-btn"><img src="${escHtml(sl.src)}" width="${
                  sl.width || 864
                }" height="${sl.height || 1080}" alt="${escHtml(
                  sl.alt || `שקף ${i + 1} מתוך ${total}`
                )}"></div></li>`
            )
            .join('');
          carouselStage.innerHTML = `<div class="cr"><ul tabindex="0" aria-label="הקרוסלה, ${total} שקפים">${slidesHtml}</ul><div class="cb"><button type="button" class="cr-prev" aria-label="לשקף הקודם">‹</button><span class="cr-count" aria-live="polite">1 / ${total}</span><button type="button" class="cr-next" aria-label="לשקף הבא">›</button></div></div>`;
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

      rdDialog.showModal();
      R.style.overflow = 'hidden';
      if (scrollBox) scrollBox.scrollTop = 0;

      const modalCr = carouselStage ? carouselStage.querySelector('.cr') : null;
      if (modalCr) initCarousel(modalCr, startSlide);
    };

    A('.js-open-report').forEach((btn) => {
      btn.addEventListener('click', () => {
        openOutputModal(btn.dataset.postSlug, Number(btn.dataset.slideIndex || 0));
      });
    });

    rdDialog.onclose = () => {
      R.style.overflow = '';
    };
    if (closeBtn) closeBtn.onclick = () => rdDialog.close();
    rdDialog.onclick = (e) => {
      if (e.target === rdDialog) rdDialog.close();
    };
    addEventListener('message', (e) => {
      if (e.data === 'close') rdDialog.close();
      if (e.data && e.data.type === 'reportHeight' && typeof e.data.height === 'number') {
        iframe.style.height = Math.max(600, Math.ceil(e.data.height)) + 'px';
      }
    });
  }

  // Project Case Study Modal (#cm)
  const cmDialog = document.getElementById('cm');
  if (cmDialog) {
    const cmBody = document.getElementById('cm-body');
    const cmHeaderTitle = cmDialog.querySelector('.cm-header-title');
    const cmClose = document.getElementById('cx-modal');

    const openCaseModal = (projectId) => {
      const proj = projectsData.find((p) => p.id === projectId);
      if (!proj || !cmBody) return;
      const cs = proj.case_study || {};
      const tagsHtml = (proj.tags || []).map((t) => `<li>${escHtml(t)}</li>`).join('');
      const relatedPosts = postsData.filter((p) => p.project_id === proj.id);

      const blocks = [
        { label: 'הבעיה', text: cs.problem || proj.problem, accent: false },
        { label: 'מה בניתי', text: cs.built || proj.summary, accent: false },
        { label: 'התוצאה', text: cs.result || proj.result, accent: true },
        { label: 'הפרט המעניין', text: cs.detail, accent: false },
      ]
        .filter((b) => b.text)
        .map(
          (b) =>
            `<div class="cm-block${b.accent ? ' accent-side' : ''}"><h4>${b.label}</h4><p>${escHtml(
              b.text
            )}</p></div>`
        )
        .join('');

      const relatedBtn = relatedPosts.length
        ? `<div class="bs"><a class="bt p bt-sm" href="#outputs" id="cm-go-outputs">לתוצרים מהמערכת (${relatedPosts.length}) ↓</a></div>`
        : '';

      if (cmHeaderTitle) cmHeaderTitle.textContent = `${proj.category} · ${proj.year}`;
      cmBody.innerHTML = `
        <p class="cm-meta">${escHtml(proj.category)} · ${escHtml(proj.year)}</p>
        <h3>${escHtml(proj.title)}</h3>
        <p class="cm-lead">${escHtml(proj.summary)}</p>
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

      cmDialog.showModal();
      R.style.overflow = 'hidden';
    };

    A('.js-open-case').forEach((btn) => {
      btn.addEventListener('click', () => openCaseModal(btn.dataset.projectId));
    });

    cmDialog.onclose = () => {
      R.style.overflow = '';
    };
    if (cmClose) cmClose.onclick = () => cmDialog.close();
    cmDialog.onclick = (e) => {
      if (e.target === cmDialog) cmDialog.close();
    };
  }

  // Copy Email Button
  const copyBtn = document.getElementById('copy-email');
  if (copyBtn) {
    const labelSpan = copyBtn.querySelector('span');
    copyBtn.onclick = async () => {
      const email = copyBtn.dataset.email || '';
      if (!email) return;
      try {
        await navigator.clipboard.writeText(email);
      } catch (e) {
        const tmp = document.createElement('textarea');
        tmp.value = email;
        tmp.style.position = 'fixed';
        tmp.style.opacity = '0';
        document.body.appendChild(tmp);
        tmp.select();
        document.execCommand('copy');
        tmp.remove();
      }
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
