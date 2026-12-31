# AutoLabs skills

Five free skills for Claude, drawn from what we learned building websites, apps and automations at [AutoLabs](https://autolabs.sassuo.com).

| Skill | What it helps with |
|---|---|
| [automation-finder](skills/automation-finder/SKILL.md) | Find which manual work is worth automating first |
| [service-business-site](skills/service-business-site/SKILL.md) | Plan a local business website that gets calls and bookings |
| [photo-clearance](skills/photo-clearance/SKILL.md) | Track photo permissions and stop uncleared pictures going live |
| [one-object-story](skills/one-object-story/SKILL.md) | Tell a founder's or company's story without the usual timeline |
| [launch-check](skills/launch-check/SKILL.md) | Catch broken links and leftover template text before clients do |

## Install

**Claude Code:** copy the skill folders you want into `~/.claude/skills/`.

```bash
git clone https://github.com/autolabs-sassuo/skills.git autolabs-skills
mkdir -p ~/.claude/skills
cp -R autolabs-skills/skills/* ~/.claude/skills/
```

**Claude app:** zip one skill folder and upload it where you manage your skills.

Then ask in your own words, for example "what should we automate first?" or "check my website before I send it to a client".

Three of the skills include a small Python script. The scripts need Python 3.9 or newer and nothing else to install.

## Need it built for you?

[Start a project with AutoLabs](https://autolabs.sassuo.com/start)
