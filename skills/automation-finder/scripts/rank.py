#!/usr/bin/env python3
"""Rank process steps by hours saved against build effort and risk.

Usage: python rank.py steps.csv
Columns: step,minutes,times_per_month,share_automatable,build_hours,risk
"""
import csv
import sys

RISK = {"low": 1.0, "medium": 0.7, "high": 0.4}


def number(row, key, line):
    try:
        value = float(row[key])
    except (KeyError, TypeError, ValueError):
        sys.exit(f"Line {line}: '{key}' must be a number.")
    if not 0 <= value < float("inf"):
        sys.exit(f"Line {line}: '{key}' must be zero or more.")
    return value


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    rows = []
    try:
        with open(sys.argv[1], newline="", encoding="utf-8-sig") as f:
            for line, row in enumerate(csv.DictReader(f), start=2):
                share = number(row, "share_automatable", line)
                if share > 1:
                    sys.exit(f"Line {line}: 'share_automatable' runs from 0 to 1.")
                risk = (row.get("risk") or "").strip().lower()
                if risk not in RISK:
                    sys.exit(f"Line {line}: 'risk' must be low, medium or high.")
                build = number(row, "build_hours", line)
                saved = number(row, "minutes", line) * number(row, "times_per_month", line) * share / 60
                # Score: hours saved in a year for each hour of building, reduced for risk.
                score = saved * 12 / max(build, 1) * RISK[risk]
                payback = f"{build / saved:.1f} months" if saved else "never"
                rows.append((score, (row.get("step") or "").strip(), saved, build, payback, risk))
    except OSError as e:
        sys.exit(f"Cannot read the file: {e}")
    if not rows:
        sys.exit("No steps found.")
    rows.sort(key=lambda r: -r[0])
    print("| # | Step | Hours saved a month | Build hours | Pays back in | Risk | Score |")
    print("|---|---|---|---|---|---|---|")
    for i, (score, step, saved, build, payback, risk) in enumerate(rows, 1):
        print(f"| {i} | {step} | {saved:.1f} | {build:g} | {payback} | {risk} | {score:.1f} |")


if __name__ == "__main__":
    main()
