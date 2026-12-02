# SPEC — Drishti, React frontend + Flask API

Supersedes the earlier Streamlit-CSS spec. The Streamlit page (`app.py`, backup `app.old.py`,
styles in `assets/theme.css`) is kept working as a fallback; this spec describes the new
React app in `frontend/` talking to `api.py`.

## 1. Overview and users
**Product:** Drishti — Career Intelligence & Readiness Platform (capstone project).
**Users:** students who want a readiness score against a target role, an upskilling plan,
alternative career options, the ESCO occupational taxonomy, and proof the models work.
**Why React:** the Streamlit page renders top-to-bottom on every interaction and its widgets
cannot be laid out the way a real dashboard needs. React keeps the form state, the result and
the charts on one screen without a server round-trip per click.

## 2. Architecture and data
| Piece | File | Port | Notes |
|---|---|---|---|
| Model logic | `core.py` | — | every threshold and message string copied from `app.py`; no UI code |
| HTTP API | `api.py` (Flask, already installed) | 127.0.0.1:5000 | `/api/meta`, `/api/parse`, `/api/evaluate`, `/api/discover`, `/api/esco`, `/api/esco/<name>`, `/api/metrics`, `/api/health` |
| UI | `frontend/` (Vite + React) | 127.0.0.1:5173 | `/api` proxied to :5000, so the browser needs no CORS |
| Assets | `model/*.pkl|json`, `data/esco_role_skill_matrix.json` | — | read once per process |

20 education levels, 37 specializations, 10 interests, 75 known skills, 55 roles, 3 006 ESCO
occupations. All of it arrives from `/api/meta` — nothing is hard-coded in the UI.

Scoring (unchanged): `raw_fit = 0.50·skill_overlap + 0.25·LR probability + 0.25·edu_factor`,
capped at 45 % (30 % when nothing matches) while an education gap exists, clamped to 3–98 %.

## 3. Page sections and layout
One screen, left navigation rail swaps the four panels (no page reloads).

- **Nav rail** — fixed, 248 px, light (white surface, dark text; `#18203a` in dark mode).
  Brand "🧭 Drishti" only (the "Intelligence Engine" badge and the tagline "AI-driven role
  readiness scoring, skill gap diagnostics, and career transition mapping." were removed — §13),
  then the four items (Target Role Analysis, Career Discovery, Industry Competencies (ESCO),
  Model Evaluation & Stats), then a live "engine loaded" dot. Collapses to a 72 px icon rail
  ≤ 900 px and to a top bar ≤ 600 px.
- **Top bar** — panel title + its caption (the same caption text as the Streamlit page).
- **Tab 1 Target Role Analysis** — grid `2fr 1fr` (form left, import right, as in the old page).
  Left card "Candidate Profile & Target Role": Target Role, Education Level, Specialization /
  Major, Primary Interest in a 2-column grid, then the full-width Current Skills & Tooling
  picker, then **Evaluate Role Readiness**. Right column: "Quick Profile Import" drop zone
  (PDF / TXT) only — the "Engine Specifications" card (K-Nearest Neighbors, Logistic Regression,
  Random Forest Ensemble, European Commission ESCO) was removed on request, see §14.
  Results replace the empty state below: score ring + verdict (1 / 3 wide), weighted-breakdown
  bars, Academic Eligibility Diagnostics (2 cards), Skill Diagnostics (acquired vs gaps +
  radar), Recommended Upskilling Plan, Alternative Career Matches (3 cards).
- **Tab 2 Career Discovery** — caption, 4 fields in 2 columns, **Discover Matching Roles**,
  then Top Recommendation / Runner-Up Match / Alternative Match cards with match bars and
  "KNN Confidence".
- **Tab 3 ESCO** — filter box (default text `data`), occupation list, description, Essential
  Skills (Mandatory) and Optional Competencies (Bonus) chip panels.
- **Tab 4 Model Evaluation & Stats** — three metric tiles, Multi-Class Performance Comparison
  table, the methodological note, Key Technical Competency Drivers (Gini Importance) as a
  ranked bar list.
- **Footer** — "Drishti • Institutional Career Intelligence Engine • Capstone Project".

## 4. Palette (5 main colours)
| Role | Hex |
|---|---|
| Ink (rail, headings) | `#0F1A24` |
| Canvas / Surface | `#F4F6F8` / `#FFFFFF` |
| Primary (actions, active nav, primary data) | `#0E7C66` |
| Warning / secondary data | `#B45309` |
| Error / low match | `#B3261E` |

Neutrals: body text `#28323B`, muted `#5C6B77`, hairline `#E1E7EB`, success tint `#E8F3F0`,
warning tint `#FBF1E4`, error tint `#FBEAE8`, info tint `#EDF1F5`.

## 5. Typography
Space Grotesk 600/700 for the brand, page titles and big numerals; Inter 400/500/600 for UI
and body (Google Fonts with a system fallback stack). Sizes: 1.65rem page title, 1.05rem card
title, 0.9rem body/labels, 0.78rem uppercase captions, score numerals 2.6rem.
Spacing scale `--s1…--s5` = 8 / 16 / 24 / 32 / 48 px; radius 14 px cards, 8 px controls,
6 px chips. `font-variant-numeric: tabular-nums` on every number.

## 6. Components and states
- **Select** — searchable combobox (55 roles, 37 specializations) with listbox popup,
  keyboard up/down/Enter/Esc, focus ring `2px #0E7C66`.
- **SkillPicker** — text filter + checkbox list + selected chips with ✕; empty state
  "No skills match that filter."; count "12 of 75 selected".
- **DropZone** — click or drag-drop; hover = dashed accent border; uploading = spinner;
  success = file chip + Remove; error callout with the API's message.
- **Callout** — success / warning / error / info, `**bold**` rendered inline, exactly the
  strings from `core.py` (including 🟢 🟡 🔴 🛑).
- **ScoreRing** — 0–100 donut, colour follows the verdict band, animates once.
- **BreakdownBars** — the three weighted parts (skills / model / degree).
- **Radar** — benchmark vs acquired per benchmark skill; hidden when there is a prerequisite notice.
- **MetricTile, DataTable, RankedBars** — Tab 4; table rows zebra, header sticky, `%` right-aligned.
- Buttons: default / primary (filled `#0E7C66`), hover darkens, active lifts nothing
  (translateY 1px), disabled while a request is in flight, spinner + label "Evaluating…".
- Empty states: a dashed placeholder card telling the user which button to press.
- Loading: skeleton blocks, never a blank white area.
- Error: "The API is not reachable" card with the two run commands.

## 7. Behaviour and data
Form state lives in React state per tab; the parsed resume fills the fields of the tab that
owns the upload (Tab 1 fills Tab 1; Tab 2 has its own copy of the four fields, as before).
Requests: `GET /api/meta` once on mount; the rest on demand. Results are kept until replaced,
and survive a nav switch (state is held in `App`). No storage, no login, no network calls
except `127.0.0.1:5173 → 5000`.

## 8. Edge cases
No skills selected → server warning string, no result panel. Unknown/empty target role →
400 from the API, shown as an error callout. Severe academic gap (`edu_gap and spec_doubt`) →
prerequisite notice only; skill diagnostics, upskilling and alternatives stay hidden (as in
`app.py`). ESCO query with no hits → "No matching occupations found."; missing matrix →
"ESCO matrix is being indexed.". Non-PDF/TXT upload → rejected client-side and by the API.
75-skill and 3 006-occupation lists are windowed (first 60 occupations, 5 gap chips + 3
secondary, 14 ESCO skills per panel) exactly like the original. Long role names never
truncate — cards size to content, nothing has a fixed text height.

## 9. Acceptance checklist
1. `python api.py` answers `/api/health` with `{"status":"ok"}` and no sklearn errors beyond the pre-existing unpickle version warning.
2. `/api/meta` supplies every dropdown; nothing is hard-coded in the UI.
3. Tab 1 with no skills shows the exact string "Please select or upload at least one skill to compute your readiness profile."
4. Tab 1 verdict bands (≥75 / ≥45 / else) and the capped score match `core.evaluate`, and the three weighted parts sum to the same `raw_fit` maths.
5. A 10th-grade profile against a degree-required role shows the 🛑 Prerequisite Notice and no skill diagnostics or alternatives.
6. Resume upload (PDF and TXT) returns "Resume parsed: N skills & X detected." and fills Education, Specialization, Interest and Skills in both Tab 1 and Tab 2 forms.
7. Tab 2 returns 3 ranked recommendations with the labels Top Recommendation / Runner-Up Match / Alternative Match and "KNN Confidence".
8. Tab 3 default query `data` lists occupations; selecting one shows description + up to 14 essential and 14 optional skills.
9. Tab 4 shows the three tiles (67.33 % / 98.67 % +31.34 % / 99.33 % +32.00 %), the benchmark table and the Gini importance list from `evaluation_metrics.json`.
10. Every heading, caption, label and message from `app.py` appears somewhere, in the same order within its tab.
11. No horizontal overflow at 1200 / 768 / 375 px; the rail collapses; the browser console is clean.
12. `app.py` still runs unchanged as the Streamlit fallback (untouched by this work).

## 10. Drishti visual system v2 (the UI-kit port)

The student supplied a Streamlit "Drishti dynamic UI kit" (`ui.py`, `example_app.py`,
`config.toml`) and asked for the app to look like it. Choice on record: **restyle the React
app** (React + Flask and all real data stay), **full animations + working dark mode**. So the
kit's *design* was ported; `config.toml` is Streamlit-only and deliberately not applied —
`app.py` keeps its own theme as the fallback.

### 10.1 Palette
**Superseded by §12** — the saffron/teal pair below was replaced by the white / blue / yellow
palette on the student's next request. The mechanism (colours live only in the tokens, no
component rewritten) is unchanged.
The kit colours were mapped onto the tokens the components already used, so no component had
to be rewritten. Light: saffron `--primary #e8912d` / `--primary-dark #c9771c`, teal
`--accent #2a9aa6`, canvas `#ffffff`, surface `#fff`, hairline `#e2e7f0`,
tints `#e4f2f3 / #fcebd6 / #f8e6e3 / #edeff5`. Dark (the kit's DARK palette): canvas
`#0e1424`, surface `#18203a`, hairline `#2a3556`, tints `#173a40 / #4a3318 / #4a2320 /
#252e4a`, light inks `#edf0f8 / #c3ccdf / #9aa5bd`.
Two ink tokens exist only to keep small text at ≥4.5:1 on the tint backgrounds:
`--accent-ink` `#1a6e78` (light) / `#6fd0da` (dark) and `--warn-ink` `#8f5708` / `#f5c37c`.
Text on saffron is `--on-primary #231602`, never white (white on `#e8912d` fails contrast).

### 10.2 Typography
`--font-display 'Bricolage Grotesque'` for the wordmark, step titles, dial number,
card/section titles and tiles; `--font-body 'DM Sans'` for everything else. Sizes in `rem`,
nothing with a fixed text height.

### 10.3 Components ported
**Hero** — was a navy panel with eyebrow, wordmark, tagline, three metrics whose numbers came
from `/api/meta` (the labels "Roles modelled / Skills tracked / Education levels" were new UI
copy, not engine strings) and a spinning eye. **Removed at the student's request — see §11**:
`components/Hero.jsx` deleted, the `.hero*` / `.eye*` rules and the `drift` / `pulse` keyframes
deleted, `--hero` token removed. The stepper is now the first block in `<main>`. **Stepper** — Discover / Evaluate / Upskill, current
step saffron with `pop`, completed step a teal tick, connector line, clickable (step 3 opens
`#upskilling` and scrolls to the roadmap). **Cards** — `rise` on mount with a small stagger,
saffron→teal top accent bar, lift on hover. **Dial** — `conic-gradient` ring that fills from 0
while the number counts up (`@property --p` as an animatable integer + `counter()`); the exact
decimal stays in the `aria-label`, the ring shows the rounded percent. **Chips** — the kit's
three states `have` / `gap` / `nice` (`.ok` / `.bad` / `.muted` kept as aliases so older markup
still works). **Roadmap** — timeline of stops on a saffron→teal spine, per-stop dot colour,
`rise` stagger. **Theme switch** — rail footer, `role="switch"`, persisted in
`localStorage('drishti-theme')`, seeded from `prefers-color-scheme`, sets
`<html data-theme>`.

### 10.4 Motion
`rise`, `grow`, `pop`, `fill`, `shimmer`, `spin` (`drift` and `pulse` were deleted with the
hero). Every one is neutralised by
one `@media (prefers-reduced-motion: reduce)` block (durations 0.001s, no iteration, no smooth
scroll); the JS scroll-to-roadmap checks the same query.

### 10.5 Acceptance checklist — visual system
1. Saffron + teal on navy, no other brand colours. — pass (audited in both themes); navy
   surfaces removed later, see §11
2. Hero: eye inside the panel, metrics real, nothing bleeding outside. — passed, then the whole
   hero was removed at the student's request (§11)
3. Stepper highlights the current step and a completed step shows a tick. — pass
4. Dial counts up to the score and the ring matches it. — pass (75 % live)
5. Gap chips amber, matched chips teal, secondary chips grey, all readable. — pass
6. Roadmap renders one stop per `upskilling` phase with bold skill names. — pass
7. Light/dark switch works, persists across reload, honours the OS default. — pass
8. No horizontal overflow and no clipped element at 1200 / 768 / 375 px, both themes. — pass
9. No contrast warning from the layout audit in either theme. — pass
10. Console clean; `prefers-reduced-motion` respected. — pass
11. Every section, label, message and order from §2–§7 unchanged. — pass
12. Not verified: full test suites / production build not run; no new test scripts written.

## 11. White surfaces (hero removed, rail turned light)

Student request, with a screenshot of the hero: *"remove this section and the background which
is dark blue change it to white and make the other changes accordingly"*. Scope settled by one
question → **"Rail white, keep Dark mode"**: the left rail becomes a white surface with dark
text and the page is white, while the Dark-mode switch and the dark palette keep working.

**Removed**
- `frontend/src/components/Hero.jsx` deleted (the wordmark, the "Institutional Career
  Intelligence Engine" eyebrow, the tagline "See which roles fit you today, and what it takes
  to reach the one you want.", the 55 / 75 / 20 metrics and the spinning eye). `<main>` now
  opens with `<Stepper>`; `Hero` is no longer imported in `App.jsx`. The `frontend/` folder is
  still untracked in git, so the deleted file is not recoverable from history — the copy of its
  content lives in §10.3 above.
- All `.hero*` / `.eye*` rules and the `drift` / `pulse` keyframes deleted from `drishti.css`;
  the `--hero` token deleted from both themes in `base.css`.

**Changed to white**
- Light `--canvas` `#f4f6fb` → `#ffffff`. Cards and the stepper now separate from the page by
  `--hairline #e2e7f0` + `--shadow-card` instead of a tinted background.
- The rail was rebuilt on theme tokens so no colour literal was left to fight the theme:
  `.rail` background `var(--surface)` / text `var(--ink-body)` / right border `var(--hairline)`;
  `.brand-name` `var(--ink)`; `.brand-badge` teal ink on `--tint-ok`; `.nav-item`
  `var(--ink-muted)` → hover `--tint-info`, active `--primary` + `--on-primary`; `.rail-foot`
  `var(--ink-muted)` with a `--hairline` top rule; `.dot` `--line-strong` / `--accent` /
  `--bad`; `.theme-track` `--tint-info` + `--line-strong`, `.theme-knob` `--ink-muted`.
  Old literals retired: `#b6c0d4`, `#9aa5bd`, `#5c6b77`, `#f0b25e`, `#40270a`, `#1b1204`,
  `#6fd0da`, `#f87171`, `rgba(255,255,255,.1)` and the saffron-tint nav hover.

**Dark mode untouched** — `[data-theme='dark']` still has canvas `#0e1424` / surface
`#18203a`, so in dark mode the rail is dark again by itself.

**Verified on the running app** (`http://127.0.0.1:5173/`, Flask on :5000)
- `look` after reload: the stepper is the first block, no hero text anywhere.
- `inspect .rail`: `rgb(255,255,255)` / text `rgb(51,61,79)` in light,
  `rgb(24,32,58)` / `rgb(195,204,223)` in dark — the switch flips both ways and persists.
- `audit` in light and in dark: one finding each, and no contrast warning.
- `responsive` at 1200 / 768 / 375 px (label `after-white`): the only finding at every width is
  the intentional 1 × 1 px `input.visually-hidden` upload field; nothing clipped, no sideways
  scroll. A visual read of the 1200 px screenshot confirms white rail and page, dark text,
  no navy panel left.
- `console`: no errors or warnings since load.
- Not run: full test suites, production build; no new tests.

## 12. White / blue / yellow palette

Student request: *"add some blue as well make the colour palatte of whte,blue and yellow"*.
The saffron + teal kit pair became three roles, so the split is fixed and every component reads
it from a token — **the whole change is in the three CSS files** (`base.css` tokens +
`base.css`/`drishti.css`/`panels.css` rules); no `.jsx` was touched (verified: no hex literal
exists in any `.jsx`, and `DataViz.jsx` paints with `var(--line-strong)` / `var(--tint-ok)` /
`var(--accent)` / `var(--ink-muted)`, so the radar recolours by itself).

**The rule**
| Colour | Token | Does |
|---|---|---|
| white | `--canvas` / `--surface` `#ffffff` | page and every surface |
| blue | `--accent #1d5bd6`, `--accent-ink #17479f`, `--on-accent #fff` | structure, data, progress, *success / matched*: active nav, current step, done-step tick, focus ring, dropzone hover, ESCO + combobox selection, brand badge, engine dot, `.chip.ok/.have`, `.dial.ok`, `.bar-fill`, `.callout.success` left border, radar |
| yellow | `--primary #f2b01e` (was saffron `#e8912d`), `--primary-dark #d1930c`, `--on-primary #2b1d02` | actions and attention: the CTA, `.chip.gap`, warnings, mid-band dial, theme-switch track, `.picker-row input` tick |
| red | `--bad #b3261e` | errors and the low-match verdict only |

**New tokens** — `--on-accent #ffffff` (text on blue; white on `#1d5bd6` ≈ 6.0:1) and
`--primary-ink #8a5b05`, because `#d1930c` as *text* on white is only ≈2.7:1: `.delta` and
`.rank-tag` now use it instead of `--primary-dark`. Text on yellow stays `--on-primary`, never
white. `--tint-ok` became a blue tint (`#e6eefb`, line `#c3d7f4`) since it now carries the
matched/ok family; `--warn` / `--warn-ink` stayed in the yellow-brown family.

**Dark equivalents** (`[data-theme='dark']`): `--accent #5b95f0`, `--accent-ink #a8c8fb`,
`--on-accent #10203c` (dark ink on the lighter blue), `--tint-ok #1a2a4d` / line `#2c4478`,
`--primary #f2b01e` with `--primary-dark #ffc847`, `--primary-ink #f5c86a`.

**Gradients** run blue → yellow now (was saffron → teal): `.card::before` top accent
(90deg), `.road::before` spine (180deg), `.rank-card .bar-fill` (90deg); roadmap stop dots go
blue-ink → blue → yellow (1st / 2nd / 3rd). `.spinner`'s ring was retuned to
`rgba(43,29,2,.32)` + `var(--on-primary)` so it still reads on the yellow button.

**Verified on the running app** (`http://127.0.0.1:5173/`, Flask on :5000)
- `inspect`, light: active nav and current step `rgb(29,91,214)` with white text;
  `.btn-primary` `rgb(242,176,30)` with `rgb(43,29,2)`; `.chip.gap` `rgb(143,87,8)` on
  `rgb(252,235,214)`; `.bar-fill` blue (`.bad` variant still `rgb(179,38,30)`).
- `inspect`, dark (switch clicked, then clicked back): `.rail` `rgb(24,32,58)` / text
  `rgb(195,204,223)`; active nav `rgb(91,149,240)` with `rgb(16,32,60)`; `.btn-primary` yellow
  with `rgb(36,26,3)`; `.brand-badge` `rgb(168,200,251)` on `rgb(26,42,77)`.
- A live evaluation (AI Engineer / B.Tech / Computer Science / AI + Analytics + Python) still
  renders the 🔴 Low Match verdict, the "Degree Upgrade Required" callout, a red `.dial.bad`
  and yellow gap chips — the semantic red/yellow survive the recolour.
- `audit` in both themes: no contrast finding; the one `overlap … "B.Tech"` report is a false
  positive (two identical inline `<strong>`s in sibling callouts of a `.grid-2`).
- `responsive` (label `after-blue`) at 1280 / 768 / 375 px: one info finding each, the
  intentional 1 × 1 px hidden upload field; nothing clipped, no sideways scroll.
- Visual reads of both themes confirm white page + white rail, blue nav/stepper, yellow CTA.
- `console`: no errors or warnings since load.
- Not run: full test suites, production build; no new tests.
- (The `.brand-badge` line above records that check; the badge is gone — see §13.)

## 13. Rail brand trimmed to the wordmark

Student request, with a screenshot of the tagline line: *"remove this and also remove
intelligence engine text which is there"*.

- `App.jsx`: deleted the `.brand-badge` "Intelligence Engine" chip and the `.brand-sub` tagline
  ("AI-driven role readiness scoring, skill gap diagnostics, and career transition mapping.")
  from the rail; the brand block is now just `🧭 Drishti`.
- Dead rules deleted with them: `.brand-badge` and `.brand-sub` in `base.css`, plus their
  `display: none` entries in the ≤900 px and ≤600 px blocks of `panels.css`.
- The footer line "Drishti • Institutional Career Intelligence Engine • Capstone Project" is a
  separate string kept from `app.py` (§3) and was **not** removed — ask if it should go too.
- The `index.html` tab title is unchanged: "Drishti | Career Intelligence & Readiness Platform".
- Verified: the page re-renders with only the wordmark in the rail; `audit` at 1440 px shows no
  error/warning finding (one info about the intentional 1 × 1 px hidden upload field), nothing
  clipped, no sideways scroll; `console` clean. Not run: full test suites, production build.

## 14. "Engine Specifications" card removed

Student request, with a screenshot of the card: *"remove this"*.

- `frontend/src/panels/TargetRole.jsx`: deleted the whole `<Card title="Engine Specifications:">`
  block (the `.spec-list` built from `meta.engine_specifications`). Tab 1's right column is now
  the "Quick Profile Import" card alone.
- Dead rules deleted with it: `.spec-list`, `.spec-list li`, `.spec-key`, `.spec-val` in
  `frontend/src/styles/panels.css` (nothing else in `frontend/` used them).
- Left alone on purpose: `/api/meta` still returns `engine_specifications` (`api.py:46`), and the
  Streamlit original still renders its own copy (`app.py:271-277`, `assets/theme.css:530-549`).
  Say so if the API field should be dropped too.
- Verified: after reload `find_on_page "Engine Specifications"` finds nothing, `audit` reports
  only the intentional 1 × 1 px hidden upload field, `console` clean. Not run: full test suites,
  production build.
