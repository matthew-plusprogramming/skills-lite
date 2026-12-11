---
name: architecture-review
description: On demand, trace one behavior through its callers and owners to decide what to keep or simplify. Use when someone asks whether a design can be simpler.
---

# Architecture review

Keep the review read-only. Use it on request, never as a routine merge check.

## Map one behavior

Name the observable result. Follow actual calls from each relevant entry point to the result, including async work and stored state. Show a compact map of caller → component → effect. Label who owns each decision or piece of state, the constraints at each boundary and any unknowns. Cite file locations, symbols or commits so a reader can retrace the path.

If the human wants to practice, show only the neutral map and evidence first. Wait for their judgment before revealing yours.

## Ask only what the trace warrants

1. **Constraints.** Before merging or removing anything, which requirement decides the choice? Check traffic, failure guarantees, supported clients, retained data and ownership.
2. **Contracts.** At a route or schema, do shipped callers and handlers agree on requests and validation rules? Find where the contract is defined. Flag unmatched calls and routes in both directions. Dynamic calls can escape a static search.
3. **Deployment and access.** For each service, store, queue, setting or permission on the path, what requires it? Compare configuration with available read-only usage and schedule records. Separate triggers, scaling, cost controls, ownership and failure isolation can justify separation.
4. **Removal.** If a path looks retired, what still depends on it? Check callers, registrations, tests, infrastructure, flags and stored values. Find last use, compatibility tests for older clients or backups, and a measurable retirement condition with a date.
5. **Duplication.** When implementations overlap, must they agree? Check how often they change together and where they diverged. Weigh sharing or a parity test against the cost of keeping independent copies.
6. **Locality.** When changes repeatedly span files, replay one recent change on paper. Which edits and callers would a different boundary spare? What work would it add?
7. **Coupling.** Before drawing conclusions from size or dependencies, count which files changed together by feature. Exclude generated files and broad mixed commits. Flag sparse history.

Use the read-only Git report from `project-retrospective` when helpful. Skip its test experiment. Support maintenance claims with changes and latency claims with traces or measurements.

## Give a short decision

Recommend **keep** or **simplify**. Name the boundary, cite the decisive evidence, explain the tradeoff and state one specific fact that would reverse the call. Keeping everything is valid. Close with what remains uncertain, how to check it and what fell outside the review.
