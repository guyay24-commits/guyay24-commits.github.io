# Live charts — how every report's charts behave

Every research report on the site uses the same live-chart layer, modelled on J.P. Morgan's
market-insights pages: charts **build themselves when they scroll into view**, **answer when you
point at them** (hover on desktop, tap on mobile), and **say how to use them** (a grey hint line).

The layer is shared site code, not per-report code:

| Piece | File | Role |
|---|---|---|
| Runtime | `src/js/report-live.js` → `assets/js/report-live.js` (`window.RL`) | reveal-on-view, tooltips, legend spotlight, staged diagrams, `RL.timeline()` |
| Styles | `src/styles/report.css` (classes `rv-*`) | animations, tooltip, readout cards, play bar |
| Modal bridge | `src/js/landing.js` (`sendVp`) | tells the report iframe which slice of it is visible |
| QA | `src/scripts/check_site.py` (`check_live_charts`) | fails if a report's `charts.js` ignores `RL` |

The report template loads `report-live.js` before the report's own `charts.js`, so a report only
writes drawing code. **Never copy the runtime into a report**: improve `report-live.js` instead,
and every report gets the change.

## Start of every `charts.tpl.js`
```js
{
const D=__DATA__;
const $=i=>document.getElementById(i);
const {RM,C:{AC,IN,MU,FA,BS,BG},sg,fx,bd,tx,ln,dot,st,narrow,esc,nb,tip,gx,gy,fd,sl,hit,RV,rv,live,stage,timeline}=RL;
…chart functions…
function draw(){if($('c1').clientWidth<100)return;hero();v1();…;stage()}
const ro=new ResizeObserver(()=>requestAnimationFrame(draw));ro.observe($('c1'));draw()}
```

## The building blocks
| Call | What it does |
|---|---|
| `rv(e, ms)` | Call first in the chart function. Hides the animated parts until the SVG is in view, plays once, then marks it done after `ms`. Safe to call on every redraw. |
| `live(e, hint, legend)` | Turns every element with `data-tip` into a hover/tap target (the rest dims, a tooltip follows the pointer). `hint` adds the grey line. `legend=true` makes legend item *k* in the `.vk` after the SVG spotlight elements with `data-s="k"`. |
| `tip(title, row, row…)` | Builds the `data-tip` attribute. Wrap signed numbers with `nb()` (LTR isolation). |
| `gx(originX, delay)` / `gy(originY, delay)` | Attributes for a `<rect>`/`<line>` that grows from the zero line (horizontal / vertical bars). |
| `fd(delay, svg)` | Wraps markup that fades in after `delay` s (value labels, totals, brackets). |
| `sl(dx, delay, svg)` | Wraps markup that slides in from `dx` px (dots travelling to their value). |
| `hit(x, y, w, h)` | Transparent rect so a whole row/column is hoverable — put it first inside the `data-tip` group. |
| `class="rv-ln" pathLength="1"` | On a `<polyline>`/`<path>`: the line draws itself. Delay with `style="--d:.5s"`. |
| `timeline(e, cfg)` | A complete time-series chart: readout cards (period + each series) above, line draw, crosshair, ▶ play and scrub slider below. See the comment in `report-live.js` for `cfg`. Use it for any long time series. |
| `stage()` | Staged reveal for HTML diagrams: `.mech`, `.dec`, or any element with `data-rv-stage`. Call it at the end of `draw()`. |

## Patterns (copy the shape, not the numbers)
**Bars** — one `data-tip` group per category, bar grows from zero, value fades in after it:
```js
D.items.forEach(([name,v],i)=>{const y=…,d=.15+i*.18;
 h+=`<g ${tip(name,nb(sg(v))+' מיליארד דולר','אפריל–ספטמבר 2026')}>`+hit(0,y-rh/2,W,rh)
  +`<rect ${gx(z,d)} x="${Math.min(z,X(v))}" y="${y-13}" width="${Math.abs(X(v)-z)}" height="26" fill="${AC}"/>`
  +fd(d+.7,tx(X(v)+8,y+5,sg(v)))+`</g>`});
```
**Stacked bars** — each segment `gx(x+w, d0+j*.2)` so the stack builds segment by segment,
`data-s="j"` on the segment group for the legend spotlight.

**Points in time** (forecast paths) — fade points in time order (`delay = .2 + column*.75`), draw the
connecting path with `rv-ln`, put a 14px transparent circle under each point as the hover target.

**Time series** — `timeline()`; the readout cards replace a legend for the plotted series.

## Rules
- Every number in a tooltip, readout card or label comes from `D` (which comes from `02_data/`).
  A tooltip may restate a number, its unit, its period and its source — never a new number.
- Order of motion follows the story the figure's `מה רואים כאן` line tells (what the reader should
  notice first appears first). Total stagger for a chart: about 1–2.5 s. Play for a timeline: ~7 s.
- Hint lines are short Hebrew sentences: what to point at, and what you get.
- Never animate on load: only through `rv()` / `timeline()` / `stage()` (they handle the modal,
  touch and reduced motion).
- Mobile: tap replaces hover automatically; keep hover targets at least ~40px tall.

## Checking
1. Open the report through the landing modal (`/?post=<slug>`), scroll to each figure: before it
   is in view its class is `rv-pre`; after the animation it is `rv-done`. No console errors.
2. Hover (desktop 1440) and tap (mobile 390) at least one target per chart: tooltip readable,
   not clipped, numbers match the text of the report.
3. For a timeline: hover moves the cards, ▶ plays to the end and resets, the slider scrubs.
4. Record a short screen video of the tour (Playwright `record_video_dir`, converted with ffmpeg)
   and send it with the screenshots before asking to merge.
