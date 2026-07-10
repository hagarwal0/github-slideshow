# Claude Code — Quick Reference

## Where Are Things Stored?

| What | Location | Scope |
|------|----------|-------|
| **Local skills** | `./.claude/skills/` | This project only |
| **Global skills** | `~/.claude/skills/` | All projects |
| **Project instructions** | `./.claude/CLAUDE.md` | This project |
| **Project setup guide** | `./.claude/SETUP.md` | This project |
| **System config** | `~/.claude/launcher-settings.json` | System-wide |
| **Sessions** | `~/.claude/sessions/` | System-wide |

## How to Find a Skill

1. Type `/help` in Claude Code to see available skills
2. Local skills come from `./.claude/skills/` (this project)
3. Global skills come from `~/.claude/skills/` (all projects)
4. Local skills **override** global skills if both exist

## Add a Local Skill to This Project

```bash
mkdir -p .claude/skills/my-skill
cat > .claude/skills/my-skill/SKILL.md << 'EOF'
---
name: my-skill
description: What this skill does
argument-hint: <expected input>
---

# Skill content
EOF
```

Then document it in `./.claude/CLAUDE.md` and commit.

## File Organization Cheat Sheet

```
Your system:
  ~/.claude/                    (global Claude Code)
    ├── skills/                 (global skills)
    ├── launcher-settings.json  (system settings)
    └── sessions/               (history)

Your project:
  ./.claude/                    (project Claude Code)
    ├── CLAUDE.md               (project instructions)
    ├── SETUP.md                (this guide)
    ├── QUICK-REFERENCE.md      (quick lookup)
    └── skills/                 (local project skills)
        └── fable-skill/
```

## Common Questions

**Q: Where did Claude save the file I just created?**  
A: In the scratchpad directory shown in the session header, or in your current working directory.

**Q: I want to use a skill in multiple projects**  
A: Move it to `~/.claude/skills/{name}/` to make it global.

**Q: I want a skill only for this project**  
A: Keep it in `./.claude/skills/{name}/` (it's already here).

**Q: How do I know which skills are available?**  
A: Type `/help` or check both `~/.claude/skills/` and `./.claude/skills/`

**Q: My skill isn't showing up**  
A: Make sure SKILL.md has proper frontmatter with `name:` field, then reload Claude Code.

## Links

- Full guide: See `./.claude/SETUP.md`
- Project info: See `./.claude/CLAUDE.md`
- Help: Type `/help` in Claude Code
