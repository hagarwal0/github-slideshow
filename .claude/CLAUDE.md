# github-slideshow

A robot powered training repository.

## Quick Links

- **[SETUP.md](./.claude/SETUP.md)** — Understanding Claude Code's file organization and local/global skills
- **[System Directory](#system-directory)** — What's in `~/.claude/`
- **[Project Structure](#project-structure)** — What's in `./.claude/`

## Skills

### Local Skills (in this project)
- **fable-skill** — Use Fable-grade structured reasoning to plan a solution, then automatically select the best and most cost-efficient Claude model (haiku, sonnet, opus, or fable) to execute it. Invoke for any task where planning quality and execution cost both matter.

### Available Global Skills
See `~/.claude/skills/` for system-wide skills available in all projects.

## Project Structure

```
./.claude/
├── CLAUDE.md          ← Project instructions (this file)
├── SETUP.md           ← File organization guide
└── skills/
    └── fable-skill/   ← Local project skill
```

## System Directory

Global Claude Code files are stored in `~/.claude/`:
```
~/.claude/
├── skills/            ← Global skills (available everywhere)
├── projects/          ← Project metadata
├── sessions/          ← Session history
└── launcher-settings.json
```

Read **[SETUP.md](./.claude/SETUP.md)** for a complete guide to Claude Code's file organization.
