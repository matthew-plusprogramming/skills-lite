# Worked example: Grouped check-in review

This is a condensed copy of a real, private review from 2026-12-02 of a prototype check-in flow. Links to private records are removed. The human had already chosen the Grouped layout and said "perhaps ask some follow-up questions".

**Before:** a build report of several screens that included the plan and the verification. The human gave it 3/5 confidence and said "Too much text I kinda glossed over it."

**After (the one screen):**

> **Grouped check-in: 2 decisions, none blocking.** Prototype only, with no app change and no deploy.
>
> Flow: How are you doing? → Next block → Easy to start? → Suggestion → Complete
>
> **Decide**
> 1. Which follow-up questions, and when? a) one tied to the chosen blocker (recommended, matches the current app) · b) only after a low rating or "Not sure" · c) none for now
> 2. Keep these answer meanings: untouched = not reported, "Not sure" = uncertain, 0 = a real rating? Yes (default) / change
>
> **Checked**
> - Pass. Phone-sized browser, standard text, 4 sizes: 48/48 (fits with no scrolling, nothing clipped, buttons at least 44 px, Back keeps answers).
> - Pass. Simulated keyboard (viewport shortened by an approximate keyboard height): 16/16.
> - Fix next. Text at 125% (a browser stand-in for larger text) on 320×568: 42/48. The Comment button goes off-screen and the blocker chips overlap. Safe default: let that screen scroll. This needs no decision.
> - Not tested. A real iPhone: the real keyboard, Safari toolbars, Dynamic Type and VoiceOver.
>
> **Removed from your plate:** *Simplified*: 1 layout, not 3. *Checked*: fit, tap targets, Back. *Checked earlier*: 196 browser screen-size checks, accepted by an independent verifier. *Out of scope*: voice, reminders, app changes.
>
> **Only you (not blocking):** a 2-minute pass on your iPhone.
>
> Evidence: links to the check script, results JSON, earlier verification and prototype (SHA-256 pinned). Each was a clickable link in the original and is omitted here because it is private.

**What the skill did here:**

- **Superseded (step 3):** which layout to use, where 3 were proposed. The human chose Grouped in the blind trial, so that choice superseded the 3-layout plan and the question was dropped.
- **Settled (step 1):** "does it fit with a simulated keyboard?" was answered by a browser script, not asked. The real iPhone keyboard is still not tested.
- **Default instead of a decision (step 2):** large-text overflow, because scrolling is safe and reversible.
- **Kept separate (step 4):** emulated, physical device and accessibility. The record keeps the fact that 8 early failures were a test bug (letters typed into a number field) and were fixed.
- **Not inferred (step 6):** the human's reply, "I really love it", was recorded as feedback on the format. It was not taken as approval to build or as a phone check.

**Outcome:** in a blind comparison of an earlier one-screen version and the build report, both drawn from the same evidence, the human gave 5/5 confidence against 3/5 and reached a concrete choice. This is one reader and one task, viewed in a fixed order, so it is weak evidence, not proof.
