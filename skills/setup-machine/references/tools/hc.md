## Herdr Core (`hc`)

- When `$HC_TERMINAL_ID` is set (inside `herdr-core`), open independent delegated agent sessions as a new Herdr tab via `herdr-app do tab.new --focus false` (via `hc exec --on <host>` when running on a remote machine, falling back to `hc run --bg --no-parent --outlive-parent` if `herdr-app` is unavailable), and run child tasks or long-running background jobs via `hc` (`hc --skill`) in interactive mode, reporting the tab/terminal ID and name; never spawn headless background conversations via Antigravity `ConversationService` API or one-shot print modes (`-p`).
- Start agent CLIs in those tabs and terminals with full permissions by default: `claude --dangerously-skip-permissions`, `codex --yolo`.
