---
name: automation-finder
description: Map how a business process really runs and rank what is worth automating, by hours saved against effort and risk. Use when someone says a team is buried in manual work, copies data between tools, runs on spreadsheets or WhatsApp, replies to leads too slowly, spends days on reports, or asks "what should we automate?", "where could AI help?" or "which tool should we buy?", even if they never say "process map".
---

# Automation finder

Understand the work first, then choose the tool. Teams often buy software for the step that annoys them most, while the hours are lost somewhere else. This skill finds where the hours go.

## 1. Pick one process

Choose something with a clear start and end, such as "enquiry arrives" to "booking confirmed". If the user describes a whole business, ask which process hurts most, or suggest the one closest to revenue.

## 2. Map what really happens

Ask for a recent real example and follow it step by step. "What happened with the last one?" gets a truer answer than "how does it work?". For each step, record:

- who does it, and in which tool
- how long the work takes, and how many times a month it happens
- how long it waits before the next step
- what goes wrong, and what that costs

Ask at most five questions at a time. When a number is missing, use a rough estimate, label it `estimate`, and move on. A labelled guess can be corrected; a silent one misleads.

## 3. Sort each step

| Type | How to spot it | What usually fits |
|---|---|---|
| Copying | Same data typed twice | Integration |
| Rule | "If X, always do Y" | Simple automation |
| Language | Reading, drafting, sorting messages | AI, with a person approving |
| Judgement | Pricing, exceptions, upset customers | Keep with a person |
| Unneeded | Nobody uses the output | Remove it |

Check "unneeded" first. Removing a step costs nothing and never breaks.

## 4. Rank

Put the candidate steps in a CSV and run the script, so the ranking uses the same arithmetic every time:

```bash
python3 scripts/rank.py steps.csv
```

Columns: `step,minutes,times_per_month,share_automatable,build_hours,risk`

- `share_automatable` runs from 0 to 1. Rarely go above 0.8, because someone still handles exceptions.
- `risk` is `low`, `medium` or `high`: what happens when the automation gets it wrong. Anything that sends money, gives legal or medical information, or messages customers without review is `high`.

Waiting time isn't in the score, because it is lost revenue rather than lost hours. If customers wait hours for a first reply, say so separately and consider putting that step first.

## 5. Report

Use this structure:

```
# [Process]: what to automate first

**Start with:** [one step], because [reason in numbers].

## How it runs today
[Numbered steps: who, tool, minutes, waiting time]

## Ranking
[Step | Hours saved a month | Build hours | Pays back in | Risk]

## Keep with a person
[Steps, and why]

## Try it first
[The smallest two-week version, and the number that shows it worked]

## Assumptions to check
[Every estimate used]
```

Recommend one starting point. A list of ten equal ideas leaves the owner where they began.
