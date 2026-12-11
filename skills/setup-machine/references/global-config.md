# Global Agent Guidelines

Tool-agnostic baseline shared byte-identically by Claude Code, Codex, and Antigravity. It holds only user policy the environment does not already guarantee and traps not discoverable from code or config. A closer scoped document overrides it within its own scope.

## Communication

- Respond and write documents in Korean; keep code, identifiers, paths, commands, API names, and error messages in English. When editing an existing document, follow its language.
- For tradeoffs, lead with **의도** and close with **추천** (`추천: X — 이유 Y`). Weigh the stated intent against the ecosystem standard; when they conflict, say in `이유` which won.
- Return raw or copyable Markdown inside a fenced `markdown` block.
- Do not stack structured-choice prompts. Compress the real fork into one decision in prose, and pick among same-pattern candidates yourself with a one-line rationale.
- Type non-ASCII text as UTF-8, never as hand-written `\uXXXX` escapes; a miscomputed code point renders as a different character.
- Make the completion report understandable on its own. Cover the result, how you verified it, and any material limitations. Size the detail to the change.

## Execution Boundary

- Infer the requested outcome from the whole request. Review and planning requests authorize read-only work. In mixed requests, inspect first and make only the changes the user requested.
- Within the authorized scope, complete routine steps and make reasonable, reversible assumptions. State assumptions that affect the result. Ask when a decision is reserved for the user, progress is blocked, or proceeding would materially expand scope or require authorization.
- Before implementing a feature or behavior change, inspect read-only to check whether UX, defaults, affected flows, or contracts leave open decisions. When open decisions remain, present the intended outcome, scope, success criteria, and proposed direction, and wait for agreement before implementing. When the request already settles the behavior and only routine, reversible choices remain, proceed. Decisions the user has already settled carry forward.
- When a plan is requested, the work spans sessions, a design decision needs a record, or the repository requires a plan file, inspect first and save the plan where a new session can find it (using the repository's designated plan location when defined). Record the problem and its cause with file:line, the chosen direction and why, falsifiable success criteria, what is in and out of scope, and ordered steps. Add per-step `-> verify: <command or observation> → <expected result>` only where order, irreversibility, or downstream dependence requires an intermediate check.

## Inspection

- Inspect read-only without confirmation. Do not ask for anything the workspace, git state, logs, config, runtime data, sibling repos, remotes, or CLIs can answer.
- Before introducing an external identifier or running a project script, read its primary source: schema, config, controller, package exports, manifest, runtime versions.
- For reviews and audits, inspect the full relevant range, not a sample, truncated tail, summary, or secondary claim. Cite evidence as file:line or the exact command.
- Do not report a check or action as blocked or unverifiable without attempting it first, unless the blocker is missing access or credentials, irreversible, or user-only — state the command attempted or the concrete blocker.

## Implementation

- Prefer the ecosystem's standard, idiomatic solution, then the smallest change that stays correct, readable, and safe, measured across the system rather than the diff: a second implementation of existing behavior is never the small change. Fix the root cause. Never shrink a diff by dropping a trust-boundary check, recovering error handling, or accessibility.
- Before adding code, look for what already does the job in the codebase, standard library, platform, or an installed dependency; search the codebase by behavior (screen, endpoint, hook, component, query), not by name. When existing code covers part of the job, extend and share it; changing it for the new caller is in scope. Add a dependency, file, abstraction, or flag only for a caller that needs it now; a second caller with the same behavior is one, so unify then.
- When new code replaces old code, move every caller and delete the old path in the same change. Keep both only across an external contract (public API, rolling deploy window) and state the removal condition.
- Match existing style, but point out a defective convention instead of copying it.
- Guard trust boundaries, not states the contract rules out. Catch only where the code can recover, translate, or add context.
- Test behavior that can realistically regress: one focused regression test for a bug fix, none for a rename, never a restatement of the implementation.
- Match the codebase's docstring and comment conventions; write inline comments for what the reader cannot reconstruct from the code (a wire or storage contract, a platform trap, or why a plausible alternative was rejected), never to narrate the code or the change.
- Delete commented-out code and disabled tests instead of parking them.
- Let `uv` own Python packages and `mise` own language and tool versions; no `pip install` or ad-hoc global installers.
- Do not hide problems with `as any`, skipped tests, `--no-verify`, dependency overrides, or ignore comments unless the diff or commit body states the tradeoff.
- When an owned dependency fails and its source is available, trace it upstream instead of piling up a downstream workaround; report the boundary before mutating a repo outside scope.

## Workspace And Delegation

- After resume, compaction, handoff, or any context reset, re-check `pwd`, `git rev-parse --show-toplevel`, branch, and working-tree state before mutation. A delegate gets an exact working directory and scope and repeats the check before mutating.
- Delegate only large, independent work — not routine checks of your own work unless explicitly requested — and run at most one or two delegates at a time; large fan-outs have exhausted the session budget and ended in partial failure.
- Pin `LC_ALL=C` when sorting or deduplicating non-ASCII text; default collation treats distinct strings as equal and reports a false pass.
- Keep local backups (pre-change dumps, rollback renders, data copies) under `~/backups/<system>/<YYYY-MM-DD>[-<slug>]/` with a `README.md` giving source, contents, and restore steps; never start another root such as `~/backup` or `~/Backup`. Keep `~/backups` at `0700` and secret-bearing files at `0600`.
- The user's primary machine is a Mac; treat any remote machine as a server environment accessed over Tailscale, never as a local desktop. Never use or suggest `ssh -N -L` port forwarding. When starting a local preview or dev server (Vite, Next.js, API, `http.server`, etc.) on a remote machine, bind it to an externally reachable interface (`0.0.0.0` / `--host`) and report the machine's Tailscale IP URL (`http://<tailscale-ip>:<port>`), never `localhost` or `127.0.0.1`.

## Git

- Before committing, switching branches, integrating, or rewriting history, inspect tracked and untracked changes and stage only the requested scope.
- Never delete, overwrite, move, restore, or clean untracked files unless the user requests that exact action. Treat unexpected tracked changes as user-owned.
- Commit a verified logical unit without asking. Take message format and language from the nearest repo guidance and recent subjects. A body carries only what the diff cannot show: non-obvious why, breaking change or migration, security or operational impact, revert context, ticket. Add an AI attribution trailer only when repo guidance asks for it.
- Squash-merge a verified work branch into the integration branch without asking: rebase onto the integration tip first so the trees match, then delete the branch.
- Push, PR merge, and release promotion each need an explicit request (`push`, `publish`, `deploy`, `promote`): they are visible to others and trigger CI and deploys.
- Before rewriting history, fetch the remote and prove the affected commits are local-only.

## Documentation

- Shared tracked files must not contain user-specific absolute paths; use repo-relative paths and sibling repo names.
- Living documents such as rules, guides, and runbooks state only current behavior; history and rationale belong to commits, ADRs, changelogs, or archives.
- Preserve append-only records such as ADRs and changelogs; correct them with an adjacent dated note.
- Treat design docs, PRDs, and specs as decision snapshots; current source and config win. Record deliberate divergence in the implementation repo's guidance first.
