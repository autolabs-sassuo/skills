---
name: photo-clearance
description: Track permission for every photo in a project and block a launch while any picture is uncleared, missing a credit or carrying hidden GPS location. Use when a site, deck, book or campaign uses photos of people, clients, news events or anything found online, when someone asks "can we use this picture?", or before a pitch or concept goes public, even if they only ask for help adding images.
---

# Photo clearance

A picture being easy to find doesn't mean it may be used. Problems usually appear at launch, when nobody remembers where a photo came from. This skill records it as each photo is added, then checks the whole folder before publishing.

This is a tracking method, not legal advice. For a dispute, or for photos of children, get qualified advice.

## Two statuses

- `cleared`: licensed, public domain, taken by the team, or permission given in writing. Needs a `proof` note saying where that evidence is.
- `pitch`: chosen for a private concept only. It must never be on a public page.

When unsure, use `pitch`. "Someone sent it to us" and "it was on their Instagram" are both `pitch`: the person in a photo often doesn't own it, the photographer does.

## The record

Keep `photos.json` beside the image folder:

```json
{
  "founder-portrait.jpg": {
    "caption": "The founder in the workshop",
    "credit": "Photo: A. Example",
    "source": "Sent by the photographer",
    "status": "cleared",
    "proof": "Email of 3 March, saved in /permissions"
  }
}
```

Fill in what is known and ask about the rest. Don't guess a photographer, date or licence, because a wrong credit is worse than a missing one.

## The check

```bash
python3 scripts/check_photos.py path/to/photos
python3 scripts/check_photos.py path/to/photos --live
```

The first form is for working drafts: it reports `pitch` photos but doesn't fail on them. `--live` fails on any photo that isn't `cleared`. Both fail on photos missing from the record, missing credits, and hidden GPS location.

The script reads files and changes nothing. It checks GPS in JPEG, PNG and WebP, and says so when it can't check a format.

Put the `--live` check in front of the production build, so that an uncleared photo stops the launch without anyone having to remember it.

## Finding pictures

1. Ask the person, family or company first. They often have better pictures than the internet.
2. Then their press office or the photographer.
3. Then archives with a clear licence. Record the licence and its link.

Give the user a request list, most important first: what the picture shows, roughly when, and who may have it. Never generate a realistic picture of a real person to fill a gap.

## Before going public

- `--live` passes.
- Credits show where the licence requires them.
- Parents or guardians agreed in writing to any photo of a child.
- A person has looked at every picture once. The script can't tell who is in it.
