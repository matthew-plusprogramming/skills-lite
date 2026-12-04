---
name: decision-review
description: On demand, turn a body of agent work into one screen the human can decide from. Settle factual questions with evidence first, then show at most three consequential decisions with what changes, evidence and uncertainty.
---

# Decision review

Use this when the human asks for a review, readback or "what do you need from me". The outcome is a decision the human can make without guessing. How well the agent performed is context, not the headline.

1. **Settle before you ask.** For every open question, check whether the repository, a test, a prototype or an existing record already answers it. Run the cheapest non-mutating check that would. A question that evidence answers is not a decision: record the answer and its link.
2. **Simplify, then combine.** Before escalating what is left, remove options that the evidence rules out, merge choices that move together, and replace a choice that has a safe, reversible default with that default. Name the default, so the human can still overrule it.
3. **Keep one current picture.** Start from a stable pointer to the existing plan, board or record, never a new one. Keep a short **Current** view there: goal and constraints; current direction, with its evidence and main uncertainty; the next thing that would change the direction or confidence. Change the relevant line in place only when something material changes, linking the evidence and naming what it supersedes. Keep superseded text visible as superseded. Add a diagram when the flow or structure is the point. Link evidence; do not paste it.
4. **Write one screen.** In this order:
   - **Headline:** how many decisions there are and whether any blocks work, for example "2 decisions, none blocking".
   - **Decide:** at most three consequential decisions, each with its options, your recommendation, what changes under each option, and the evidence and main uncertainty behind the recommendation. If none remain, write "No decisions needed" and stop asking.
   - **Checked:** each claim with its result and how it was checked. Keep these apart, never merged into one "tested": emulated (a browser at phone size, a simulator), a physical device, and accessibility (larger text, screen reader). Anything not run is "Not tested", in words.
   - **Removed from your plate:** each question that was settled, simplified, combined or ruled out of scope, with a one-word tag.
   - **Only you can do:** steps that need the human's own device, account or judgment, marked as blocking or not. A missing device must not block work that can be done without it.
5. **Cut for presentation, not for the record.** The screen can be lossy: drop detail that does not change a decision and put it behind a link. The record stays complete: evidence, counts, failures and harness errors you fixed.
6. **Preserve what is the user's.** Do not change user-owned work, scope or earlier decisions in order to make the review simpler. Note the conflict and leave it as one of the decisions. Do not claim a check you did not run, and do not read approval into praise.

Before sending, read the screen as the human on a phone. Ask: can they act on it without guessing, is every pass count backed by a link, and is everything not tested marked as such? See [example.md](example.md) for a worked case.
