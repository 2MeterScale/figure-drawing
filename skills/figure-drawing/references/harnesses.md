# Harness mapping

Capabilities named in SKILL.md are written without tool names. Look up your harness here. If a row says "not available", do the step yourself, in order, in the main thread.

| Capability (word used in SKILL.md) | Claude Code | Codex CLI | Gemini CLI | OpenCode | Cursor | Copilot / VS Code | Goose | Amp |
|---|---|---|---|---|---|---|---|---|
| Skill location | `.claude/skills/` | `.agents/skills/` | `.gemini/skills/` or `.agents/skills/` | `.opencode/skills/`, `.claude/skills/`, `.agents/skills/` | `.cursor/skills/` | `.github/skills/` | `.agents/skills/` | unverified |
| Invoke by hand | `/name` | `$name` or `/skills` | ask by name (`activate_skill`) | ask by name | unverified | `/name` | unverified | unverified |
| Read a file | Read | shell / file tool | file tool | read tool | file tool | file tool | developer tools | unverified |
| Run a shell command | Bash | shell | shell tool | bash tool | terminal | terminal tool | shell | unverified |
| Run a shell command in the background | Bash `run_in_background` | unverified | unverified | unverified | unverified | unverified | unverified | unverified |
| Spawn a sub-agent | Agent tool; `.claude/agents/*.md` | ask "spawn an agent"; `.codex/agents/*.toml` | `.gemini/agents/*.md` | `subagent` tool; `.opencode/agents/*.md` | `.cursor/agents/` (unverified) | skill `context: fork` (experimental) | unverified | unverified |
| Several sub-agents in parallel | several Agent calls in one message | yes; cap `agents.max_concurrent_threads_per_session` | unverified | child sessions run in background | unverified | not available (unverified) | unverified | unverified |
| Message a running agent | SendMessage | steer by asking; `/subagents` | not available | unverified | unverified | not available | unverified | unverified |
| Cheap model for mechanical jobs | `model: haiku` | `model` in agent TOML | `model:` in agent file | `model: provider/model` | unverified | unverified | unverified | unverified |
| Strong model for design and hard causes | `model: opus` | `model`, `model_reasoning_effort` | `model:` | `model: provider/model#high` | unverified | unverified | unverified | unverified |
| Persistent memory file | CLAUDE.md and memory dir | AGENTS.md | GEMINI.md | AGENTS.md | rules / AGENTS.md | `.github/copilot-instructions.md` / AGENTS.md | unverified | AGENTS.md |
| Scheduled or periodic wake-up | `/loop`, `schedule` | not available (use OS cron + CLI) | not available (use OS cron + CLI) | not available (use OS cron + CLI) | unverified | unverified | unverified | unverified |
| Ask the user a question | AskUserQuestion | plain message | plain message | plain message | plain message | plain message | plain message | plain message |
| Keep a checklist | TodoWrite | plan tool | unverified | todo tool | unverified | unverified | unverified | unverified |

Cells marked unverified were not confirmed from primary sources (checked 2026-12-12); confirm before relying on them, and replace with the exact value or "not available".

## Fallback when the harness has no skills
1. Add to the always-on file (AGENTS.md or equivalent): "For <task>, read `<path>/SKILL.md` first."
2. Or paste the SKILL.md body into the rules file or first message.
3. Read `references/` files on demand from disk; if the harness cannot read disk, paste only the one needed.

## Fallback when a capability is "not available"
- Sub-agent: do the job in the main thread, then re-read the result as a reviewer would.
- Parallel: run one after another, smallest first.
- Message a running agent: end each hand-off with a final report; start a new agent for follow-ups.
- Model choice: use the one model you have; shorten the step instead.
- Wake-up: ask the user to re-run, or use OS cron.

## Used by this family
- Blind reviewer: `figure-drawing-review` asks for a fresh, independent judge (two, taking the lower score). Use a sub-agent row above if your harness has one; otherwise do a separate pass in a new conversation or context that sees only the PNGs, the brief and the score table. Judges may run in parallel; if not, one after another.
- Rendering SVG to PNG: any of `rsvg-convert -z 2`, `resvg`, or a headless Chromium-family browser with `--screenshot` (examples in `figure-drawing-review`). macOS: `sips`.
- Scripts: `scripts/mannequin.py`, `scripts/face34.py`, `scripts/pixelcheck.py` are Python 3 standard library only; run them with `python3`. Tests: `python3 -I -m unittest discover -s scripts` in each skill folder.
- No other tool is needed. Drawing is writing SVG (or code that emits it), viewing the render, and measuring your own coordinates in Python.
