# Claude Code Setup Guide

This guide explains how Claude Code organizes files, skills, and configuration across your system and projects.

## Directory Structure

### Global Location: `~/.claude/`

This is your **system-wide Claude Code directory**, located in your home directory. It contains:

```
~/.claude/
├── skills/                    # Global skills (available in all projects)
│   └── session-start-hook/   # Example: skill for setting up sessions
├── projects/                  # Project metadata and settings
├── sessions/                  # Session history and state
├── launcher-settings.json     # Claude Code launcher configuration
└── [other system files]
```

**What lives here:**
- Global skills that you want available everywhere
- System-wide Claude Code settings
- Session history and caches
- Project-specific metadata

### Project Location: `./.claude/`

This is your **project-specific Claude Code directory**, checked into version control. It contains:

```
./.claude/
├── CLAUDE.md                  # Project instructions & documentation
├── SETUP.md                   # This file
├── skills/                    # Project-local skills (only in this repo)
│   └── fable-skill/          # Example: Fable reasoning skill
│       └── SKILL.md          # Skill definition
└── settings.json             # Project-specific settings (optional)
```

**What lives here:**
- Project instructions (`CLAUDE.md`)
- Local skills specific to this project
- Project-specific Claude Code configuration
- Version-controlled documentation

## Local vs Global Skills

### Global Skills
- **Location**: `~/.claude/skills/`
- **Scope**: Available in ALL projects on your machine
- **Shared**: Can be used across different repositories
- **Examples**: `session-start-hook`, utility skills you create once and reuse

### Local (Project) Skills
- **Location**: `./.claude/skills/` (in your project)
- **Scope**: Only available in THIS project
- **Committed**: Checked into git with the project
- **Examples**: Project-specific workflows, custom automation for this repo

**When to use which:**
- Use **global skills** for tools you use across multiple projects
- Use **local skills** for project-specific workflows or training materials

## File Organization

### CLAUDE.md (Project Instructions)
Located at `./.claude/CLAUDE.md`, this file contains:
- Project description and overview
- Documentation about local skills
- Guidelines and best practices for this project
- References to important files or resources

### SKILL.md (Skill Definitions)
Each skill is defined in its own directory:
```
./.claude/skills/{skill-name}/
└── SKILL.md                   # Skill definition with frontmatter
```

SKILL.md format:
```markdown
---
name: skill-name
description: What this skill does
argument-hint: <description of expected input>
---

# Implementation or instructions
```

### settings.json (Optional Project Configuration)
If you need Claude Code-specific settings for this project, create `./.claude/settings.json`:
```json
{
  "permissions": ["allow npm", "allow git"],
  "environment_variables": {
    "PROJECT_NAME": "github-slideshow"
  }
}
```

## Current Project Setup

This project has:
- ✅ `.claude/CLAUDE.md` — Project instructions
- ✅ `.claude/skills/fable-skill/` — Local fable-skill for advanced planning
- ⚪ `.claude/settings.json` — Optional, not yet configured

## How Skills Work in Claude Code

When you type `/skill-name` in Claude Code:

1. Claude searches **local skills first** (`./.claude/skills/`)
2. Then searches **global skills** (`~/.claude/skills/`)
3. Returns the first match

If a skill exists in both places, the **local version takes precedence** — useful for overriding global skills in a specific project.

## Adding a New Local Skill

1. Create a directory under `./.claude/skills/`:
   ```bash
   mkdir -p .claude/skills/my-skill
   ```

2. Create `.claude/skills/my-skill/SKILL.md`:
   ```markdown
   ---
   name: my-skill
   description: What this skill does
   argument-hint: <expected input>
   ---

   # Skill content
   Write your skill implementation here.
   ```

3. Document it in `./.claude/CLAUDE.md`:
   ```markdown
   ## Skills
   - **my-skill** — Description of what it does
   ```

4. Commit and push to git

## Configuration Locations

| Location | Purpose | Scope |
|----------|---------|-------|
| `~/.claude/launcher-settings.json` | Claude Code launcher config | System-wide |
| `./.claude/CLAUDE.md` | Project instructions | This project |
| `./.claude/settings.json` | Project-specific settings | This project |
| `.claude/keybindings.json` | Custom key bindings (in home dir) | System-wide |

## Common Tasks

### "Where did Claude save that file?"
- Files created during a session go to the **scratchpad directory** (shown in session header)
- Artifacts are saved to claude.ai
- Code changes go to the working directory you're in

### "I want a skill in all my projects"
Place it in `~/.claude/skills/{skill-name}/` — it will be available globally.

### "I want a skill only for this project"
Place it in `./.claude/skills/{skill-name}/` — it's committed with the repo.

### "How do I see what skills are available?"
Use the `/help` command in Claude Code, or check both:
- `~/.claude/skills/` (global)
- `./.claude/skills/` (local to this project)

## Troubleshooting

**"I can't find my skill"**
- Check if it's in `~/.claude/skills/` (global) or `./.claude/skills/` (local)
- Make sure the SKILL.md file has proper frontmatter
- Reload Claude Code

**"My skill isn't working"**
- Verify SKILL.md is in the correct location
- Check the frontmatter format (must have `name:` field)
- Make sure there are no syntax errors in the skill definition

**"I want to move a skill from local to global"**
- Copy `./.claude/skills/{skill-name}` to `~/.claude/skills/{skill-name}`
- You can remove it from the project if you no longer need the local version

## Summary

- **Global skills** (`~/.claude/skills/`) → used everywhere
- **Local skills** (`./.claude/skills/`) → project-specific, committed to git
- **CLAUDE.md** → project documentation
- **settings.json** → optional project configuration

Everything is organized and clear. You now know exactly where things are stored!
