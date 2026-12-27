/* report-live.js — shared live-chart runtime for every research report on the site.
 *
 * Each report's charts.js (generated from content/reports/<slug>/source/charts.tpl.js) draws
 * its own SVGs and uses this runtime for everything that should behave the same in all reports:
 *   - reveal on view (also inside the landing-page modal, where the report is an auto-height iframe)
 *   - hover / tap tooltips with dimming of the other items
 *   - legend spotlight
 *   - staged reveal of HTML diagrams (.mech, .dec, [data-rv-stage])
 *   - RL.timeline(): a complete time-series chart with readout cards, crosshair, play and scrub
 * Styling lives in src/styles/report.css (classes rv-*). Numbers always come from the report's D.
 * Documentation for authors: .agents/skills/publish-research/live-charts.md
 */
(() => {
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ── colours (CSS variables, so dark/light switch without redraw) ── */
  const C = {
    AC: 'var(--accent)', IN: 'var(--text)', MU: 'var(--text-muted)', FA: 'var(--text-faint)',
    BS: 'var(--border-strong)', BG: 'var(--bg)',
  };

  /* ── SVG text helpers ── */
  const sg = (v, d = 2) => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d);
  const fx = (v, d = 2) => (v < 0 ? '−' : '') + Math.abs(v).toFixed(d);
  // SVG text has no CSS bidi isolation: Hebrew labels get an RTL embedding, numbers inside them an LTR one
  const bd = (s) => {
    s = String(s);
    return /[\u0590-\u05FF]/.test(s)
      ? '\u202B' + s.replace(/[+−±]?\d[\d.,]*%?(?:–[+−]?\d[\d.,]*%?)?/g, (m) => '\u202A' + m + '\u202C') + '\u202C'
      : s;
  };
  const num = (v) => (v && v.toFixed ? v.toFixed(1) : v);
  const tx = (x, y, s, o = '') => `<text x="${num(x)}" y="${num(y)}" ${o}>${bd(s)}</text>`;
  const ln = (x1, y1, x2, y2, c, o = '') => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${c}" ${o}/>`;
  const dot = (x, y, c, hollow, r = 6) =>
    `<circle cx="${x}" cy="${y}" r="${r}" fill="${hollow ? C.BG : c}" stroke="${c}" stroke-width="${hollow ? 2.6 : 0}"/>`;
  const st = (c, w = 500, s = 13) => `style="fill:${c};font-weight:${w};font-size:${s}px"`;
  const narrow = (e) => e.clientWidth < 560;

  /* ── live-chart markup helpers ── */
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
  const nb = (s) => `<bdi dir="ltr">${s}</bdi>`;
  // tooltip content for a hover target: tip('title', 'row', 'row'…) → data-tip="…"
  const tip = (t, ...rows) =>
    `data-tip="${esc('<b>' + t + '</b>' + rows.filter(Boolean).map((r) => '<span>' + r + '</span>').join(''))}"`;
  // grow horizontally from x=o / vertically from y=o, after d seconds
  const gx = (o, d, extra = '') => `class="rv-gx" style="transform-origin:${o.toFixed(1)}px 0;--d:${d.toFixed(2)}s" ${extra}`;
  const gy = (o, d, extra = '') => `class="rv-gy" style="transform-origin:0 ${o.toFixed(1)}px;--d:${d.toFixed(2)}s" ${extra}`;
  // fade in after d seconds
  const fd = (d, s, extra = '') => `<g class="rv-fd" style="--d:${d.toFixed(2)}s" ${extra}>${s}</g>`;
  // slide in horizontally from dx px away
  const sl = (dx, d, s) => `<g class="rv-sl" style="--dx:${dx.toFixed(1)}px;--d:${d.toFixed(2)}s">${s}</g>`;
  // transparent hit area that makes a whole row/column hoverable
  const hit = (x, y, w, h) =>
    `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(0, w).toFixed(1)}" height="${h.toFixed(1)}" fill="transparent"/>`;

  /* ── visibility: window, or the slice the landing modal reports for this iframe ── */
  const RV = (() => {
    const L = [];
    const emb = window !== top;
    let vp = null;
    let fb = false;
    const vis = (el) => {
      const r = el.getBoundingClientRect();
      let a;
      let b;
      if (emb && !fb) {
        if (!vp) return false;
        a = vp.top;
        b = vp.bottom;
      } else {
        a = 0;
        b = innerHeight;
      }
      return Math.min(r.bottom, b) - Math.max(r.top, a) > Math.min(r.height * 0.4, 220);
    };
    const chk = () => {
      for (let k = L.length - 1; k >= 0; k--) {
        if (vis(L[k][0])) {
          const cb = L[k][1];
          L.splice(k, 1);
          cb();
        }
      }
    };
    addEventListener('message', (e) => {
      if (e.data && e.data.type === 'vp') {
        vp = e.data;
        chk();
      }
    });
    addEventListener('scroll', chk, { passive: true });
    addEventListener('resize', chk);
    if (emb) {
      try {
        parent.postMessage({ type: 'vpReq' }, '*');
      } catch (x) {}
      setTimeout(() => {
        if (!vp) {
          fb = true;
          chk();
        }
      }, 3000);
    }
    return {
      on(el, cb) {
        if (RM) return cb();
        L.push([el, cb]);
        requestAnimationFrame(chk);
      },
    };
  })();

  /* rv(svg): hide the chart's animated parts until it scrolls into view, then play once */
  function rv(e, dur = 2600) {
    if (e.dataset.rv) return;
    e.dataset.rv = 1;
    if (RM) {
      e.classList.add('rv-done');
      return;
    }
    e.classList.add('rv-pre');
    RV.on(e, () =>
      requestAnimationFrame(() =>
        requestAnimationFrame(() => {
          e.classList.remove('rv-pre');
          setTimeout(() => e.classList.add('rv-done'), dur);
        })
      )
    );
  }

  /* live(svg, hint, legend): tooltips for every [data-tip] inside, optional hint line,
     optional legend spotlight (legend item k highlights elements with data-s="k") */
  function live(e, hint, legend) {
    if (e.dataset.live) return;
    e.dataset.live = 1;
    const host = e.parentElement;
    if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
    const tp = document.createElement('div');
    tp.className = 'rv-tip';
    tp.setAttribute('aria-hidden', 'true');
    host.appendChild(tp);
    let vk = e.nextElementSibling;
    if (!(vk && vk.classList.contains('vk'))) vk = null;
    if (hint) (vk || e).insertAdjacentHTML('afterend', `<p class="rv-hint">${hint}</p>`);
    const hide = () => {
      tp.classList.remove('on');
      e.classList.remove('rv-hl');
      e.querySelectorAll('.rv-on').forEach((x) => x.classList.remove('rv-on'));
    };
    const show = (ev) => {
      const t = ev.target.closest ? ev.target.closest('[data-tip]') : null;
      if (!t || !e.contains(t)) return hide();
      if (!t.classList.contains('rv-on')) {
        e.querySelectorAll('.rv-on').forEach((x) => x.classList.remove('rv-on'));
        t.classList.add('rv-on');
        tp.innerHTML = t.getAttribute('data-tip');
      }
      e.classList.add('rv-hl');
      tp.classList.add('on');
      const hb = host.getBoundingClientRect();
      const tw = tp.offsetWidth;
      const th = tp.offsetHeight;
      let x = ev.clientX - hb.left + 16;
      let y = ev.clientY - hb.top + 16;
      if (x + tw > hb.width - 4) x = ev.clientX - hb.left - tw - 16;
      if (x < 4) x = 4;
      if (y + th > hb.height) y = ev.clientY - hb.top - th - 12;
      tp.style.left = x + 'px';
      tp.style.top = y + 'px';
    };
    e.addEventListener('pointermove', show);
    e.addEventListener('pointerdown', show);
    e.addEventListener('pointerleave', (ev) => {
      if (ev.pointerType !== 'touch') hide();
    });
    document.addEventListener('pointerdown', (ev) => {
      if (!e.contains(ev.target)) hide();
    });
    if (legend && vk) {
      vk.querySelectorAll('span').forEach((s, k) => {
        s.dataset.k = k;
        const on = () => {
          e.classList.add('rv-spot');
          e.querySelectorAll(`[data-s="${k}"]`).forEach((x) => x.classList.add('rv-son'));
        };
        const off = () => {
          e.classList.remove('rv-spot');
          e.querySelectorAll('.rv-son').forEach((x) => x.classList.remove('rv-son'));
        };
        s.addEventListener('pointerenter', on);
        s.addEventListener('pointerleave', off);
        s.addEventListener('pointerdown', (ev) => {
          ev.preventDefault();
          e.classList.contains('rv-spot') ? off() : on();
        });
      });
    }
  }

  /* stage(): staged reveal for HTML diagrams (.mech, .dec, or any element with data-rv-stage) */
  function stage(root = document) {
    root.querySelectorAll('.mech,.dec,[data-rv-stage]').forEach((el) => {
      if (el.dataset.rv) return;
      el.dataset.rv = 1;
      if (RM) return;
      el.classList.add('rv-pre');
      RV.on(el, () => requestAnimationFrame(() => requestAnimationFrame(() => el.classList.remove('rv-pre'))));
    });
  }

  /* timeline(svg, cfg): time-series chart with readout cards above, crosshair on hover/tap,
     ▶ play and a scrub slider below. Call it from the chart's draw function (it redraws on resize).
     cfg = {
       rows:   [[period, v1, v2, …], …]              // from D
       x:      period → number (e.g. 2026.25)
       label:  period → readout label ('רבעון 2 · 2026')
       unit:   'רבעון'                                // first readout card title
       series: [{name, col, color, width, swatch}]   // first = accent, drawn on top
       fmt:    value → text (default sg)
       y:      {lo, hi, ticks:[…], tick: v → text}
       xTicks: […], xTicksNarrow: […]
       refs:   [{v, label, at}]                       // dashed reference lines (optional)
       m:      {l, r, rNarrow, t, b}                  // margins (optional)
       playMs: 7000, hint: 'text'
     } */
  function timeline(e, cfg) {
    const S = e._tl || (e._tl = { i: null, head: null, raf: 0, rev: RM });
    const id = e.id;
    const g = cfg.rows;
    const n = g.length;
    const fmt = cfg.fmt || ((v) => sg(v));
    const $ = (s) => document.getElementById(id + s);
    const playTxt = '▶ הפעלה';
    const stopTxt = '❚❚ עצירה';

    if (!$('-read')) {
      const cards = [`<div><span>${cfg.unit || 'תקופה'}</span><b id="${id}-q"></b></div>`]
        .concat(
          cfg.series.map(
            (s, k) =>
              `<div><span><i class="sw ${s.swatch || ''}"></i>${s.name}</span><b id="${id}-v${k}" class="num${k === 0 ? ' ac' : ''}"></b></div>`
          )
        )
        .join('');
      e.insertAdjacentHTML(
        'beforebegin',
        `<div class="rv-read" id="${id}-read" style="grid-template-columns:1.3fr${' 1fr'.repeat(cfg.series.length)}" aria-live="polite">${cards}</div>`
      );
      e.insertAdjacentHTML(
        'afterend',
        `<div class="rv-ctl"><button type="button" class="rv-play" id="${id}-p" aria-label="הפעלה: מעבר על כל התקופה">${playTxt}</button>` +
          `<input type="range" id="${id}-s" dir="ltr" min="0" max="${n - 1}" value="${n - 1}" aria-label="בחירת תקופה"></div>` +
          (cfg.hint ? `<p class="rv-hint">${cfg.hint}</p>` : '')
      );
      $('-p').onclick = () => (S.raf ? stop() : play());
      $('-s').oninput = (ev) => {
        stop();
        S.head = +ev.target.value;
        set(S.head);
      };
      const pick = (ev) => {
        if (!S.xs) return;
        const b = e.getBoundingClientRect();
        const px = ev.clientX - b.left;
        let k = 0;
        let dm = 1e9;
        S.xs.forEach((x, j) => {
          const d = Math.abs(x - px);
          if (d < dm) {
            dm = d;
            k = j;
          }
        });
        stop();
        S.head = null;
        set(k);
      };
      e.classList.add('rv-tl');
      e.addEventListener('pointermove', pick);
      e.addEventListener('pointerdown', pick);
      e.addEventListener('pointerleave', (ev) => {
        if (ev.pointerType !== 'touch' && !S.raf) {
          S.head = null;
          set(null);
        }
      });
    }

    function set(i) {
      S.i = i;
      const k = i == null ? n - 1 : i;
      $('-q').textContent = cfg.label(g[k][0]);
      cfg.series.forEach((s, j) => ($('-v' + j).textContent = fmt(g[k][s.col])));
      $('-s').value = k;
      const cr = $('-cr');
      const x = $('-x');
      if (!cr || !S.xs) return;
      cr.setAttribute('width', S.head == null ? S.W : S.xs[S.head] + 1.5);
      e.classList.toggle('rv-partial', S.head != null);
      if (i == null) {
        x.style.display = 'none';
        return;
      }
      x.style.display = '';
      const X = S.xs[k];
      $('-xl').setAttribute('x1', X);
      $('-xl').setAttribute('x2', X);
      cfg.series.forEach((s, j) => {
        $('-x' + j).setAttribute('cx', X);
        $('-x' + j).setAttribute('cy', S.Y(g[k][s.col]));
      });
    }
    function play() {
      const from = S.head != null && S.head < n - 1 ? S.head : 0;
      const dur = (cfg.playMs || 7000) * (n - 1 - from) / (n - 1);
      const t0 = performance.now();
      $('-p').textContent = stopTxt;
      e.classList.add('rv-playing');
      const step = (t) => {
        const k = Math.min(n - 1, from + Math.round(((t - t0) / dur) * (n - 1 - from)));
        S.head = k;
        set(k);
        if (k < n - 1) S.raf = requestAnimationFrame(step);
        else {
          S.raf = 0;
          S.head = null;
          $('-p').textContent = playTxt;
          e.classList.remove('rv-playing');
          set(null);
        }
      };
      S.raf = requestAnimationFrame(step);
    }
    function stop() {
      if (!S.raf) return;
      cancelAnimationFrame(S.raf);
      S.raf = 0;
      $('-p').textContent = playTxt;
      e.classList.remove('rv-playing');
    }

    // draw
    const W = e.clientWidth;
    const H = +e.getAttribute('height');
    const nw = narrow(e);
    const m = Object.assign({ l: 34, r: 110, rNarrow: 78, t: 16, b: 30 }, cfg.m || {});
    const l = m.l;
    const r = nw ? m.rNarrow : m.r;
    const t = m.t;
    const b = m.b;
    const x0 = cfg.x(g[0][0]);
    const x1 = cfg.x(g[n - 1][0]);
    const X = (v) => l + ((v - x0) / (x1 - x0)) * (W - l - r);
    const { lo, hi } = cfg.y;
    const Y = (v) => t + ((hi - v) / (hi - lo)) * (H - t - b);
    const tick = cfg.y.tick || ((v) => (v ? sg(v, 0) : '0'));
    let h = '';
    for (const v of cfg.y.ticks) h += ln(l, Y(v), W - r, Y(v), v ? C.BS : C.IN, v ? '' : 'stroke-width="1.4"') + tx(l - 6, Y(v) + 4, tick(v), 'text-anchor="end"');
    for (const rf of cfg.refs || []) {
      h += ln(l, Y(rf.v), W - r, Y(rf.v), C.MU, 'stroke-dasharray="5 5" stroke-width="1.6"');
      if (!nw && rf.label) h += tx(X(rf.at != null ? rf.at : (x0 + x1) / 2), Y(rf.v) - 8, rf.label, `text-anchor="middle" ${st(C.MU, 500, 12.5)}`);
    }
    for (const y of nw ? cfg.xTicksNarrow || cfg.xTicks : cfg.xTicks) h += tx(X(y), H - 8, y, 'text-anchor="middle"');
    const pl = (s) =>
      `<polyline class="rv-ln" pathLength="1" points="${g.map((p) => X(cfg.x(p[0])).toFixed(1) + ',' + Y(p[s.col]).toFixed(1)).join(' ')}" fill="none" stroke="${s.color}" stroke-width="${s.width || 2}" stroke-linejoin="round"/>`;
    const z = g[n - 1];
    const xe = X(cfg.x(z[0]));
    h += `<clipPath id="${id}-clip"><rect id="${id}-cr" x="0" y="0" width="${W}" height="${H}"/></clipPath>`;
    h += `<g clip-path="url(#${id}-clip)">${cfg.series.slice().reverse().map(pl).join('')}</g>`;
    h += `<g class="rv-end">`;
    cfg.series.forEach((s, j) => {
      const yy = Y(z[s.col]);
      h += dot(xe, yy, s.color) + tx(xe + 10, yy - 2, s.name, st(s.color, 600)) + tx(xe + 10, yy + 16, fmt(z[s.col]), st(s.color, 600, 16));
    });
    h += `</g><g id="${id}-x" style="display:none" pointer-events="none"><line id="${id}-xl" y1="${t}" y2="${H - b}" stroke="${C.MU}" stroke-width="1"/>`;
    cfg.series.forEach((s, j) => (h += `<circle id="${id}-x${j}" r="5.5" fill="${s.color}" stroke="${C.BG}" stroke-width="2"/>`));
    h += `</g>`;
    e.innerHTML = h;
    S.W = W;
    S.Y = Y;
    S.xs = g.map((p) => X(cfg.x(p[0])));
    if (!S.rev) {
      S.rev = true;
      e.classList.add('rv-pre');
      RV.on(e, () => requestAnimationFrame(() => e.classList.remove('rv-pre')));
    }
    set(S.i);
  }

  window.RL = {
    RM, C, sg, fx, bd, tx, ln, dot, st, narrow,
    esc, nb, tip, gx, gy, fd, sl, hit,
    RV, rv, live, stage, timeline,
  };
})();
