---
name: hero-data-refresh
description: >-
  Use this skill when the user asks to refresh or update the background CLI
  commands in the landing page hero (or the macro-skill terminal showcase) with
  fresh, real official economic data and dates from israel-macro-data.
---

# Hero Data Refresh

The design system (`design/design-tokens.json` → `web.motion.code_lines.content`)
requires that background CLI lines in the hero contain **only authentic commands
from the `israel-macro-data` skill, with an accurate date next to every figure**.

## Procedure
1. Activate and follow the `israel-macro-data` skill to fetch fresh, verified official values:
   - Bank of Israel policy rate (`MNT_RIB_BOI_D`) — latest observation + date.
   - USD/ILS representative exchange rate (`RER_USD_ILS`) — last 3 observations + dates.
   - Optional refresh of CPI (`cbs.py index-get 120010`) or US 10Y (`fred.py get DGS10`).
2. Never invent or estimate a number; if an API call fails, keep the last verified dated figure and tell the user.
3. Update `content/site.json`:
   - `hero.code_lines` (preserve 5 lines with their `num`, `left`, `top` coordinates and concise command/output strings).
   - `work.macro_skill.terminal_blocks` (update the live sample output rows and dates).
4. Rebuild and verify:
   ```bash
   python3 src/scripts/build.py
   python3 src/scripts/check_site.py
   ```
5. Report the updated series codes, exact dates, and values to the user.
