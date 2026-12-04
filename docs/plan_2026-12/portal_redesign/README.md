# C2O welcome page redesign (December 2026)

The page at https://c2o.live (`sim/tools/portal.py`, port 8090) now follows a mission through
its lifecycle, from concept to orbit. Code: `sim/tools/portal.py` (page, probes, script),
`sim/tools/portal_catalog.py` (stages and engineering tools, all strings marked for the
catalogue), `sim/tools/portal_icons.py` (icon sprite and hero picture). French strings are in
`sim/packages/smo-common/src/smo_common/ui/i18n/tools/fr.json`. Tests:
`sim/tests/test_common/test_portal.py`.

## Layout, top to bottom

1. **Title bar** (shared `tool_frame`): C2O mark, "Welcome to C2O", signed-in account and sign
   out, logbook, Dark | Light, EN | FR.
2. **Mission strip** (instructors only, as before): simulator link, spacecraft mode from
   telemetry, next pass.
3. **Hero**: "Take a CubeSat mission from concept to orbit", one paragraph on what C2O is, and
   three ways in (start with the concept, fly EOSAT-1, course videos). The picture beside it
   draws the Earth, an orbit, the spacecraft and the seven stages as numbered dots in their
   stage colours.
4. **Mission lifecycle**: an ordered list of the seven stages as in-page links
   (Design, Detailed design, Build, Test, Launch, Operate, Review) with arrows between them and
   a note that review feeds the next concept.
5. **The stages**, an ordered list. Each stage has a numbered node on a vertical rail in its
   colour, an `h2` title, a subtitle (for example "Concept and Phase A"), one sentence on the
   stage's goal, its tool cards, and one sentence on what it hands to the next stage. That last
   line is how the page shows the connections between tools.
   - Design: SpaceCDF.
   - Detailed design: the tools host home page, then se_trace, struct, fe_bridge, thermnet,
     powerbal, adcsbud, gnc_lab, dvbud, orbenv, radenv, mmod, sclink, optpay, dependability.
   - Build: pcb, harness, fpga_flow, fsw_kit, mfg.
   - Test: fsw_sil, testlevels, ait_kit.
   - Launch: launch_if.
   - Operate: mission control, planner, radio view, delayed telemetry, orbit tools, wall
     display, documentation.
   - Review: review_pack, compliance.
6. **Learn**: course videos for everyone; drafts for review only for instructors and the
   accounts in `SMO_DRAFT_REVIEWERS` (unchanged rule).
7. **Instructor screens**: instructor console, scenario generator and ADCS failure viewer, each
   card tagged "Instructors only". A student or reviewer sees a locked note without the names.

Each card has an icon, the tool name, a one-line purpose, an arrow and a live status line. The
whole card is the link. SpaceCDF and mission control are the two primary cards (accent wash).

## Status and the tools host

A new `Service("tools", ..., (8100,))` (ground, everyone) probes the engineering tools host.
Each engineering tool links to `https://tools.<domain>/<tool>` (locally
`http://<host>:8100/<tool>`). While the host is down, every tool card and the host card show
"Coming soon" and stop being links. When the host answers `/api/tools` with a list of names
(a JSON list or `{"tools": [...]}`, entries may be strings or `{"key"|"name": ...}`), only the
listed tools become links; unknown names are dropped. Without a list, all tools count as
available. `portal_dark_en_desktop_tools-up.png` shows the host up and listing seven tools.

A card that cannot be used loses its `href` (kept in `data-href`), so it is neither clickable
nor in the tab order, and its status text says why ("Coming soon", "Not available right now",
"Starting up, try again in a minute").

**Deployment follow-up (outside this change):** `deploy/gcp/common.sh` needs a `TOOLS` row for
the host (`tools tools 8100 ground all ...`). The cloud-label test accepts `tools` as the one
host that may still be missing from that table.

## Visual rules kept

Tokens only: the page CSS contains no hex or rgb values. Stage colours are the eight
categorical tokens (`--cat-1` to `--cat-8`); text never takes a stage colour. The accent stays
the interactive colour (primary action, primary cards, focus). One exception to the four type
sizes: the hero heading is 1.5 x `--fs-title` (30 px; 24 px below 720 px), the only display
size on any C2O screen.

## Accessibility checks done

| Check | How | Result |
|---|---|---|
| Contrast of new colours | `test_stage_colours_pass_the_graphics_contrast_floor` reads `shared/ui-tokens/c2o.tokens.json` and uses `tools/check_contrast.py` (`ratio`, then `main()`) | every stage colour >= 5.0:1 on surfaces 0 to 2 in both themes (floor 3:1); palette floors pass |
| Rendered text contrast | script over every text node in `<main>` in Chrome, computed colour against nearest opaque background | lowest 7.95:1 dark, 7.57:1 light |
| axe-core 4.14.1 | Playwright + Chrome, tags wcag2a/aa, wcag21a/aa, wcag22aa, best-practice; dark/light, EN/FR, 1440 and 375 px, tools host down and up (16 runs) | no violations from the page; 2 to 3 `label-content-name-mismatch` nodes in the shared title bar (logbook button and EN/FR buttons, `tool_frame.py` / `components.js`), not changed here; `color-contrast` "incomplete" only where axe cannot see behind the decorative stage rail (pseudo-element) |
| Reflow | viewport 320 px and 640 px (200 % zoom of 1280 px), EN and FR | no horizontal scroll (scrollWidth 305 and 625, scrollbar gutter included) |
| Keyboard | Tab through the page | skip link, bar controls, three hero actions, the seven stage links, then every usable card in lifecycle order; unusable cards are skipped |
| Focus | `:focus-visible` outline from the design system plus an accent border on cards | visible in both themes |
| Screen readers | stages and the flow are ordered lists with `h2` headings; icons, rail, nodes, arrows and the hero picture are `aria-hidden` | order does not depend on the arrows |
| Motion | the hover lift on cards is inside `prefers-reduced-motion: no-preference`; the design system removes transitions under `reduce` | no animation |
| Language | every new string has a French entry (Canadian usage, OQLF spacing before colons); stage titles use the `stage` context so they read as nouns ("Conception", "Essais") | tests check every string |

## Screenshots

`portal_<theme>_<lang>_<desktop|375>.png`: dark and light, English and French, at 1440 px and
375 px, full page, with the tools host down (the state today) and the other services mostly up
(radio view down to show an unavailable card). `portal_dark_en_desktop_tools-up.png`: the tools
host up and listing seven tools.
