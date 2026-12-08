# Agent Skills (`psw7205/skills`)

**English** | [한국어](./README.ko.md)

An open-source collection of **41 modular, agent-agnostic Agent Skills** for Claude Code, Codex CLI, OpenCode, and Antigravity. Packaged with `.claude-plugin/marketplace.json` for direct installation via `npx skills add psw7205/skills`.

Rather than collecting loose prompt snippets, this repository codifies recurring engineering workflows into self-contained `SKILL.md` specifications paired with deterministic runtime scripts (`scripts/`) and reference documentation (`references/`) where needed.

## Highlights

- **Token & Review Discipline:** [`session-cost-audit`](./skills/session-cost-audit/SKILL.md) (analyzes Claude Code transcripts for cache-rebuild triggers and token waste), [`diff-review`](./skills/diff-review/SKILL.md) (cost-laddered read-only review), [`diff-trim`](./skills/diff-trim/SKILL.md) (behavior-preserving diff cleanup), [`codebase-review`](./skills/codebase-review/SKILL.md), and [`self-feedback-loop`](./skills/self-feedback-loop/SKILL.md) (plan-driven review-fix-verify-commit cycles).
- **Safe Git & Cross-Agent Continuity:** [`commit-regroup`](./skills/commit-regroup/SKILL.md) (soft-reset commit regrouping with tree-equality verification), [`git-diagnosis`](./skills/git-diagnosis/SKILL.md) (churn and bug-cluster hotspot analysis), [`trace-change-why`](./skills/trace-change-why/SKILL.md), [`worktree-lifecycle`](./skills/worktree-lifecycle/SKILL.md), and cross-agent handoff/adapter workflows ([`session-bridge`](./skills/session-bridge/SKILL.md), [`pstack-codex`](./skills/pstack-codex/SKILL.md)) spanning Claude Code, Codex CLI, and OpenCode.
- **Deterministic Operational Runbooks:** [`agent-native-audit`](./skills/agent-native-audit/SKILL.md) (7-axis agent-readiness audit), [`rn-cdp-bridge`](./skills/rn-cdp-bridge/SKILL.md) (React Native 0.77+ Metro CDP debugging), [`tailnet-server-hardening`](./skills/tailnet-server-hardening/SKILL.md), [`repo-mirror`](./skills/repo-mirror/SKILL.md), and [`mac-disk-reclaim`](./skills/mac-disk-reclaim/SKILL.md).

## Installation

Install directly from GitHub:

```bash
npx skills add psw7205/skills
```

Install a single skill:

```bash
npx skills add psw7205/skills --skill diff-review
```

Install globally across all supported agents from a local clone:

```bash
npx skills add . -g --all
```

Run a local smoke test:

```bash
npx skills add ./
```

## Skill Catalog

Categories below are human-facing navigation metadata matching `.claude-plugin/marketplace.json`. Automatic invocation is governed by each skill's `SKILL.md` `description`.

### Git & Version Control

| Skill | Description | Example Triggers |
|------|-------------|------------------|
| `commit-msg` | Recommends commit messages matching repo conventions with guardrail checks (does not run `git commit`) | `"commit message"`, `"what should I commit as"`, `"커밋 메시지 추천"` |
| `commit-regroup` | Reorganizes local unpushed commits into logical units via soft-reset and verifies byte-identical final tree | `"regroup commits"`, `"tidy commits before push"`, `"커밋 묶어줘"` |
| `trace-change-why` | Traces the intent and rationale behind code changes across session transcripts, `git blame`, and commit history | `"why was this changed?"`, `"explain this commit"`, `"왜 이렇게 바꿨어?"` |
| `git-diagnosis` | Audits codebase health from Git history by cross-referencing churn and bug clusters to surface high-risk hotspots | `"codebase audit"`, `"diagnose this project"`, `"코드베이스 진단"` |
| `worktree-lifecycle` | Identifies the 4 git worktree lifecycle stages (`setup`/`working`/`prep`/`cleanup`), fast-path decisions, and pre-squash checks | `"worktree cleanup"`, `"squash merge"`, `"worktree 만들까"` |

### Workflow & Session

| Skill | Description | Example Triggers |
|------|-------------|------------------|
| `rough` | Writes direction-and-sequence rough docs and reviews readiness without leaking implementation detail | `"rough out"`, `"is this rough ready?"`, `"러프 잡아줘"` |
| `diff-review` | Read-only review for diffs, staged changes, and PRs using a cost ladder (inline -> single reviewer -> gated fan-out) | `"review this diff"`, `"PR review"`, `"코드 리뷰해줘"` |
| `diff-trim` | Single behavior-preserving pass that strips bloat (restating comments, single-use wrappers, impossible guards, mirror tests) from added hunks | `"trim the diff"`, `"diff 다이어트"`, `"커밋 전에 정리"` |
| `codebase-review` | Multi-axis read-only review of an entire codebase (architecture, refactoring, performance, security, tests) | `"review the whole codebase"`, `"코드베이스 전체 리뷰해줘"` |
| `self-feedback-loop` | Iterative plan-driven `review -> fix -> verify -> commit` loop until material findings are exhausted | `"review and fix"`, `"adversarial review and fix"`, `"피드백 루프 시작"` |
| `pstack-codex` | Entry point mapping Cursor-targeted `pstack` skills, tools, models, and transcript paths into Codex and its subagents | `"use pstack in Codex"`, `"poteto-mode in Codex"`, `"Codex에서 pstack"` |
| `compound` | Captures solved problems into searchable `docs/solutions/` records with YAML frontmatter (`problem -> root cause -> fix -> reusable pattern`) | `"capture this solution"`, `"save this lesson"`, `"이 문제 자산화해줘"` |
| `session-history` | Summarizes a session into a decision-focused history and handoff note | `"save session"`, `"wrap up"`, `"세션 정리해줘"` |
| `daily-work-report` | Compiles daily work reports in Markdown from Claude Code/Codex transcripts across machines and GitHub commits | `"daily report"`, `"work report"`, `"오늘 한 일 정리"` |
| `session-bridge` | Locates Claude Code, Codex CLI, or OpenCode transcripts by UUID or partial ID and produces a cross-agent handoff summary | `"resume this agent session"`, `"bridge claude codex session"`, `"claude 세션 이어서"` |
| `session-cost-audit` | Aggregates Claude Code transcript token usage into cost-equation terms (turns, context size, cache-rebuild triggers, tool output, subagent models, effort) and anti-pattern flags | `"session cost audit"`, `"where do my tokens go"`, `"세션 비용 분석"` |
| `repo-prd-sync` | Guardrails for manual pull-in, back-sync, and drift checks between an implementation repo and a PRD/design repo | `"repo prd sync"`, `"sync PRD with repo"`, `"PRD 반영"` |
| `figma-spec-sync` | Routes Figma spec sync from mechanical snapshot extraction (Markdown + PNG) and structural delta to implementation alignment plans | `"figma sync"`, `"figma 뭐 바뀌었나"`, `"figma 스냅샷 받아"` |

### Development Environment

`(manual)` marks skills invoked explicitly via `/name` or `$name` (`disable-model-invocation: true`). `(one-off)` marks skills intended to be run on demand via `npx skills use psw7205/skills@<name>` without permanent installation.

| Skill | Description | Example Triggers |
|------|-------------|------------------|
| `setup-machine` | `(manual)` Entry point for workstation agent setup and drift convergence (`sync.py check`/`apply`/`remove`) across Claude Code, Codex, and Antigravity (global rules, output style, statusline, shell/artifact guards, verify-gate, session log) | `"/setup-machine"`, `"새 머신 셋업"`, `"싱크 맞춰줘"` |
| `setup-dotfiles` | `(manual)` Installs and reconciles shell, git/delta, Homebrew, and `mise` baselines with `.local`/`[include]` overrides plus Tab session completion for `claude --resume` and `codex resume` | `"/setup-dotfiles"`, `"dotfiles 설치"`, `"Brewfile 적용"` |
| `tmux` | Interacts with processes outside the agent shell via `tmux` (`send-keys`, `capture-pane`) for SSH hosts, dev servers, builds, and peer agents | `"check dev server logs"`, `"run in another terminal"`, `"서버 확인해줘"` |
| `cmux-help` | Practical guide to the `cmux` CLI covering mental models and pitfalls while delegating live command catalogs to `cmux --help` | `"cmux help"`, `"cmux sidebar"`, `"cmux 사용법"` |
| `setup-herdr` | `(one-off)` Ports and verifies `herdr` TUI `config.toml` across OSes (byte-exact transfer, 3-step `config check`, remote attach key ownership) | `"setup herdr"`, `"port herdr config"`, `"herdr 설정 이식"` |
| `setup-herdr-app` | `(manual)` Installs and reconciles layout-free desktop Herdr app overlay mods (`quick-prompts`, `close-guard`, `pane-edge-left`/`right`) and keys via `install.py check`/`apply` | `"/setup-herdr-app"`, `"herdr 앱 mod 설치"` |
| `hc-agent-refresh` | `(manual)` Resumes idle outdated Claude Code / Codex sessions inside `herdr-core` (`hc`) terminals after CLI upgrades (dry-run by default) | `"/hc-agent-refresh"`, `"에이전트 업데이트 반영"` |
| `setup-remote-display` | `(manual)` Configures BetterDisplay virtual-display mirroring for single-framebuffer VNC on macOS and a `pf` anchor restricting port `5900` to Tailscale | `"/setup-remote-display"`, `"원격 디스플레이 켜줘"` |
| `repo-mirror` | Parallel `rsync` mirroring of multi-repo workspaces to external drives, Macs, or Linux/WSL (preserves `.git`, excludes build artifacts, handles NFD->NFC normalization) | `"backup my repos"`, `"mirror repositories to linux"`, `"WSL로 레포 복사"` |
| `tailnet-server-hardening` | Runbook and 3-point read-only audit script for migrating cloud VM admin access to Tailscale and closing public SSH (key expiry, effective `sshd`, dual firewalls, CDN allowlists, break-glass paths) | `"close public SSH"`, `"tailscale server audit"`, `"서버 SSH 포트 닫기"` |
| `mac-disk-reclaim` | Reclaims disk space on macOS dev machines via read-only measurement scripts, rebuild-cost tiers (A/B/C), checksum-verified deletion, and VM `fstrim` | `"free up disk space on mac"`, `"clean developer caches"`, `"디스크 용량 확보"` |
| `karabiner-rules` | Authors and debugs Karabiner-Elements complex modifications (post-remap modifier matching, macOS shortcut conflicts, `select_input_source` races, silent lint pitfalls) | `"karabiner complex modification"`, `"remap modifier karabiner"`, `"karabiner 안 먹어"` |
| `rn-cdp-bridge` | Debugs React Native 0.77+ Metro CDP (`console.log` and network bridge), reproduces release crashes in debug+Metro, and resolves physical-device toolchain pitfalls | `"Metro logs missing"`, `"RN CDP debugging"`, `"console.log 안 보여"` |
| `agent-native-audit` | Scores a repository's agent-readiness across 7 axes (Action Parity, Tool Primitives, Doc Coverage, Hook Coverage, Log Access, Workflow Coverage, Knowledge Capture) with P1/P2/P3 recommendations | `"agent-native audit"`, `"audit this repo for agents"`, `"agent-native 점검"` |

### Authoring Tools

| Skill | Description | Example Triggers |
|------|-------------|------------------|
| `prompt` | Diagnoses, refines, or generates prompts across `SKILL.md`, system prompts, and API prompts | `"refine prompt"`, `"polish prompt"`, `"프롬프트 다듬어줘"` |
| `humanizer` | Detects AI-generated writing patterns and rewrites text into natural prose (with dedicated Korean translationese cleanup) | `"humanize this"`, `"remove AI writing"`, `"AI 티 제거"` |
| `skill-guide` | Specification, directory structure, frontmatter, and workflow guide for creating or updating skills in this repository; reports per-skill invocation counts from Claude Code transcripts | `"create a new skill"`, `"스킬 만들어줘"`, `"SKILL.md 작성"` |
| `clean-memory` | Scans project memory for duplicates against global `CLAUDE.md` and promotes universal rules globally | `"clean memory"`, `"promote memory"`, `"메모리 정리해줘"` |

### Implementation Patterns

| Skill | Description | Example Triggers |
|------|-------------|------------------|
| `api-crud-pattern` | Pre-implementation checklist for backend CRUD APIs covering domain shape, soft-delete/restore, recursive delete, identifiers, projections, conflicts, and scoped/tree resources | `"CRUD API pattern"`, `"REST resource design"`, `"CRUD API 구현"` |
| `test-code-guide` | Three-mode test guide (design check, authoring rules, review) guarding against implementation mirroring, hollow coverage, flakiness, and test coupling | `"write tests"`, `"test review"`, `"테스트 짜줘"` |

### Utilities

| Skill | Description | Example Triggers |
|------|-------------|------------------|
| `video-subtitle-dl` | Downloads, translates, and converts video subtitles (`yt-dlp`) with priority selection between manual and auto-generated captions | `"download subtitles"`, `"자막 다운로드"`, `"유튜브 자막 가져와"` |
| `ncloud-docs` | Fetches Naver Cloud Platform documentation via `llms.txt` index and raw `.md` sources, avoiding WAF/SPA/summary pitfalls | `"NCP API spec"`, `"ncloud 문서 확인해"` |
| `synology-nas` | Bundled CLI (`scripts/syno`) for listing, searching, and downloading files from Synology NAS DSM File Station with session caching and certificate fingerprint pinning | `"download from NAS"`, `"find file on NAS"`, `"NAS 파일 찾아줘"` |

## Adding a Skill

1. Create `skills/<skill-name>/SKILL.md`:

```yaml
---
name: skill-name
description: "Clear description including trigger conditions"
---

# Skill instructions (Markdown)
```

2. Register the skill in `.claude-plugin/marketplace.json` under the matching category in `plugins[].skills`:

```json
"skills": [
  "./skills/<skill-name>"
]
```

> Skills not listed in `.claude-plugin/marketplace.json` fall into "Other" in `npx skills add`.

Add `references/` for supporting documents and `scripts/` for deterministic runtime scripts only when needed.

## Verification

```bash
find skills -maxdepth 2 -name SKILL.md | sort
rg -n '^name:|^description:' skills/*/SKILL.md
git status --short
```

## Repository Structure

```
skills/
├── skills/
│   └── <skill-name>/
│       ├── SKILL.md       # Entry point (frontmatter: name, description)
│       ├── references/    # Optional: supporting reference docs
│       └── scripts/       # Optional: deterministic runtime scripts
├── .claude-plugin/
│   └── marketplace.json   # Category manifest for `npx skills add`
├── docs/                  # Skill-building references and plan archives
├── AGENTS.md              # Repository guidelines
├── LICENSE                # MIT License
├── README.md              # English README
└── README.ko.md           # Korean README
```

List all files across skills with `find skills -type f | sort`.

## Contributing

Read [AGENTS.md](./AGENTS.md) before making changes.

## License

[MIT](./LICENSE)
