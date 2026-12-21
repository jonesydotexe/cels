# CELS-010 · Learner accessibility review

Scope covers the local study server, foundation diagnostic, saved reviews, error book and browser backup flow on draft PR 1. Target [WCAG 2.2 levels A and AA](https://www.w3.org/TR/WCAG22/). This is a scoped engineering review. Full conformance remains unverified.

## Source review and fixes

| Criteria | Finding and change |
| --- | --- |
| 1.3.1, 3.3.2, 4.1.2 | Named the help dialog, added persistent labels to filters and associated the exercise prompt and criterion with their inputs. |
| 1.4.3, 1.4.11 | Study control outlines against white were 1.69 to 1 and are now 5.23 to 1. Foundation button borders changed from 2.97 to 5.73 to 1. Ratios use sRGB relative luminance. Check actual rendered colours, including focus, disabled and hover states. |
| 1.4.4, 1.4.10, 1.4.12 | Allowed navigation, form labels and task rows to wrap, used relative type sizes and kept the decorative landscape clear of narrow-screen text. |
| 2.1.4, 2.4.1, 2.4.2 | Added a tab-specific shortcut switch and skip link. Study page titles track the selected section. |
| 2.4.3, 2.4.7, 2.4.11 | Improved keyboard focus outlines and moved focus after actions remove or disable controls. Avoided a fixed error banner covering controls. |
| 3.3.1, 4.1.3 | Removed the five-second notice timeout. Search updates an existing status region. Save and download actions provide focusable feedback. |

## Automated checks

Run the CELS validation workflow. The browser job uses synthetic records, Playwright Chromium and axe-core 4.10.3 with WCAG A and AA tags through 2.2. The local equivalent is to set AXE_CORE to a trusted axe.min.js path and run `python3 -B browser_accessibility.py` after installing Playwright Chromium. No scanner or third-party service is loaded by the shipped UI.

Run 6 found zero automated violations across 14 states. Axe flagged contrast for further inspection on the eight study states. Incomplete checks remain review items. The expanded suite reports affected selectors, includes the focused skip link and checks for horizontal document overflow with text spacing overrides, 320 CSS pixels and 200% root font size at 640 pixels. The latter is a scaling simulation. It cannot demonstrate full browser zoom support or detect all clipping.

## Manual checks still required

- Use keyboard alone for each full journey in both directions. Check focus order, visibility, modal return, validation recovery and shortcut opt-out.
- Use TalkBack on Android and a desktop screen reader. Verify control names, exercise context, statuses, dates and recovery consent. Test the actual sequence and timing of speech.
- Inspect contrast for all incomplete results and interaction states. Check forced colours, native selects, progress indicators and file controls.
- At real 200% and 400% browser zoom and with user spacing overrides, inspect clipping, wrapping and readability. Repeat in landscape on a physical phone.
- Check pointer targets, speech control, reduced motion and a preview expiring during a slow recovery. Confirm the learner can preview again without losing their selected file or alias.

Record device, browser, assistive technology, steps and observed result before closing a manual item. Use synthetic data only.
