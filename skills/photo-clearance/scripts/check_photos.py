#!/usr/bin/env python3
"""Check that every photo in a folder is recorded, credited, cleared and free of GPS data.

Usage: python check_photos.py FOLDER [--record photos.json] [--live]
Reads only. Exits with 1 when something must be fixed.
"""
import argparse
import json
import struct
import sys
from pathlib import Path

READABLE = {".jpg", ".jpeg", ".png", ".webp"}
IMAGES = READABLE | {".avif", ".heic", ".heif", ".tif", ".tiff", ".gif"}


def exif_blocks(data):
    """Yield raw TIFF blocks holding EXIF from a JPEG, PNG or WebP."""
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 4 <= len(data) and data[i] == 0xFF:
            if data[i + 1] == 0xFF:
                i += 1
                continue
            if data[i + 1] == 0xDA:
                break
            size = struct.unpack(">H", data[i + 2:i + 4])[0]
            body = data[i + 4:i + 2 + size]
            if data[i + 1] == 0xE1 and body[:6] == b"Exif\0\0":
                yield body[6:]
            i += 2 + size
    elif data[:8] == b"\x89PNG\r\n\x1a\n":
        i = 8
        while i + 8 <= len(data):
            size, kind = struct.unpack(">I4s", data[i:i + 8])
            if kind == b"eXIf":
                yield data[i + 8:i + 8 + size]
            i += 12 + size
    elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        i = 12
        while i + 8 <= len(data):
            kind, size = struct.unpack("<4sI", data[i:i + 8])
            if kind == b"EXIF":
                body = data[i + 8:i + 8 + size]
                yield body[6:] if body[:6] == b"Exif\0\0" else body
            i += 8 + size + size % 2


def has_gps(tiff):
    order = {b"II": "<", b"MM": ">"}.get(tiff[:2])
    if not order:
        return False

    def tags(offset):
        count = struct.unpack_from(order + "H", tiff, offset)[0]
        return {
            struct.unpack_from(order + "H", tiff, offset + 2 + n * 12)[0]:
            struct.unpack_from(order + "I", tiff, offset + 10 + n * 12)[0]
            for n in range(count)
        }

    try:
        first = tags(struct.unpack_from(order + "I", tiff, 4)[0])
        # 0x8825 points to the GPS section; tags 2 and 4 are latitude and longitude.
        return 0x8825 in first and bool({2, 4} & set(tags(first[0x8825])))
    except struct.error:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--record", type=Path, help="default: FOLDER/photos.json or beside FOLDER")
    parser.add_argument("--live", action="store_true", help="fail on photos that are not cleared")
    args = parser.parse_args()
    if not args.folder.is_dir():
        sys.exit(f"Not a folder: {args.folder}")

    options = [args.record] if args.record else [args.folder / "photos.json", args.folder.resolve().parent / "photos.json"]
    path = next((p for p in options if p.is_file()), None)
    if path is None:
        sys.exit("No photos.json found. Create one, or pass --record.")
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        sys.exit(f"{path} is not valid JSON: {e}")
    if not isinstance(record, dict) or not all(isinstance(v, dict) for v in record.values()):
        sys.exit(f"{path} must hold one entry for each file name.")

    errors, notes = [], []
    files = sorted(p for p in args.folder.rglob("*") if p.is_file() and p.suffix.lower() in IMAGES)
    names = {p.relative_to(args.folder).as_posix(): p for p in files}
    for name, file in names.items():
        if file.suffix.lower() in READABLE:
            if any(has_gps(block) for block in exif_blocks(file.read_bytes())):
                errors.append(f"{name}: contains hidden GPS location")
        else:
            notes.append(f"{name}: GPS not checked for this format")
        entry = record.get(name)
        if entry is None:
            errors.append(f"{name}: not in the record")
            continue
        status = entry.get("status")
        if status not in ("cleared", "pitch"):
            errors.append(f"{name}: status must be 'cleared' or 'pitch'")
        elif status == "pitch":
            (errors if args.live else notes).append(f"{name}: not cleared for public use")
        elif not entry.get("proof"):
            errors.append(f"{name}: marked cleared without proof")
        if not entry.get("credit"):
            errors.append(f"{name}: no credit")
    notes += [f"{name}: in the record, but no such file" for name in record if name not in names]

    for line in notes:
        print("note  ", line)
    for line in errors:
        print("FIX   ", line)
    print(f"{len(names)} photos, {len(errors)} to fix, {len(notes)} notes.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
