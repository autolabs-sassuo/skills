---
name: launch-check
description: Check a live website before sharing it with clients or customers, and find the embarrassing problems first - broken links, pages that are down or unpaid, leftover template text, missing titles and previews, pages hidden from Google. Use when someone says a site is ready, asks "can you check my website?", is about to send a link to a client, has just deployed or moved hosting, or wants a portfolio's links checked.
---

# Launch check

Check the site the way a new visitor meets it: signed out, from the public address. A build that passes on the developer's computer can still be paused, hidden from search or linking to a page that no longer exists.

## 1. Run the script

```bash
python3 scripts/launch_check.py https://example.com
python3 scripts/launch_check.py https://example.com --pages 30
```

It needs only Python 3. It opens up to 15 pages of the site by default, then tests the links it found. It sends ordinary page requests, submits nothing and changes nothing. Only run it on a site the user owns or was asked to check.

| Level | Meaning |
|---|---|
| `FIX` | Visitors will notice: page down, broken link, missing title, template text, visible file listing |
| `CHECK` | May be intended: hidden from Google, no preview image, blocked link |

Codes worth explaining to the owner:

- **402**: the hosting is paused or unpaid. Look at billing first.
- **403, 429 or 999**: the other site probably blocks automatic checks. Open it by hand before calling it broken.
- **An open file listing**: the server shows its folder contents. If the owner doesn't recognise the files, ask the host to look for a break-in.

## 2. Look for what the script can't see

Open the site on a phone-sized screen and check:

- The first screen says what this is, for whom, and what to do next.
- The main button works. If it sends a message or takes money, ask the owner before testing it, and use test details.
- Phone, email and address are correct. Confirm them with the owner, not only with the page.
- Prices, dates, names and the copyright year are current.
- Every claim, logo and review is real, and may be shown.
- Pages built only by JavaScript: the script reads the HTML the server sends, so it may see little there.

## 3. Report

```
# Launch check: [site]

**Verdict:** Ready / Ready after [n] fixes / Not ready

## Fix before sharing
[Problem, page, how to fix it. Worst first]

## Worth checking
[Items that may be on purpose]

## Checked and fine
[Short list]

## Not checked
[Anything skipped, and why]
```

Never write "all good" about something that wasn't tested. "Not checked" is what lets the owner trust the rest.
