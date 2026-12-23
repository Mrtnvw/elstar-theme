#!/usr/bin/env python3
"""Stops anything personal from reaching this repository.

Looks at every file, at every version of every file in the history, at commit messages and at author addresses.
Runs before each push (git config core.hooksPath .githooks), in the Validate workflow and before each release.

  python3 tools/privacy-check.py                  the general rules below
  python3 tools/privacy-check.py --words FILE     also a private list of words, one per line, kept outside the repository
  python3 tools/privacy-check.py --reviewed       mark the current images as looked at

Images can show things no rule can find. So each one has to be looked at by a person, and its fingerprint added to
tools/images-reviewed.txt. An image that is not in that list fails the check.
"""
import hashlib
import os
import re
import subprocess
import sys

ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip()
REVIEWED = "tools/images-reviewed.txt"
IMAGE = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".mp4", ".webm")

RULES = {
    "e-mail address": r"[\w.+-]+@(?!noreply\.anthropic\.com|anthropic\.com|users\.noreply\.github\.com|example\.(?:com|org))[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b",
    "network address": r"\b(?!127\.0\.0\.1|0\.0\.0\.0)(?:\d{1,3}\.){3}\d{1,3}\b",
    "device address": r"\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b|\b0x00[0-9a-f]{14}\b",
    "access token": r"\beyJ[\w-]{10,}\.[\w-]{10,}|\bgh[pousr]_\w{20,}|\bgithub_pat_\w+|\bsk-[\w-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY",
    "home address on the internet": r"\b[\w-]+\.(?:ui\.nabu\.casa|duckdns\.org|local)\b|/api/webhook/\w+",
    "coordinates": r"\b(?:latitude|longitude|lat|lon|lng)\b\W{1,4}-?\d{1,3}\.\d{3,}",
    "postal code": r"\b[1-9]\d{3} [A-Z]{2}\b",
    "phone number": r"(?<![\w.])\+\d{2}[ -]?\d(?:[ -]?\d){7,}\b|\b06[ -]?\d(?:[ -]?\d){7}\b",
    "bank account": r"\b[A-Z]{2}\d{2} ?[A-Z]{4} ?\d{4} ?\d{4}",
}
# Metadata that an image can carry: place, camera, author, date, editing history.
METADATA = [b"eXIf", b"Exif\x00", b"tEXt", b"iTXt", b"zTXt", b"tIME", b"http://ns.adobe.com/", b"<x:xmpmeta", b"photoshop:"]


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, check=True).stdout


def everything():
    """Yields (where, path, content) for the working copy and for all of the history."""
    for path in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").decode().split("\0"):
        full = os.path.join(ROOT, path)
        if path and os.path.isfile(full):
            with open(full, "rb") as f:
                yield "now", path, f.read()
    for line in git("rev-list", "--objects", "--all").decode().splitlines():
        sha, _, path = line.partition(" ")
        if path and git("cat-file", "-t", sha).strip() == b"blob":
            yield sha[:7], path, git("cat-file", "blob", sha)


def main():
    args = sys.argv[1:]
    listed = os.path.join(ROOT, REVIEWED)
    if "--reviewed" in args:
        known = {p: hashlib.sha256(d).hexdigest() for w, p, d in everything() if w == "now" and p.lower().endswith(IMAGE)}
        old = set(open(listed).read().split("\n")) if os.path.exists(listed) else set()
        with open(listed, "w") as f:
            f.write("\n".join(sorted((old | {f"{h}  {p}" for p, h in known.items()}) - {""}, key=lambda x: x[66:] + x)) + "\n")
        print(f"{len(known)} images marked as looked at")
        return 0
    words = []
    if "--words" in args:
        with open(args[args.index("--words") + 1], encoding="utf-8") as f:
            words = [w.strip() for w in f if w.strip() and not w.startswith("#")]
        if not words:
            print("The private word list is empty.")
            return 1
    rules = {k: re.compile(r, 0 if k in ("postal code", "bank account") else re.I) for k, r in RULES.items()}
    if words:
        # "_" and digits count as an edge, so a name inside an entity name is found too.
        rules["word from the private list"] = re.compile(r"(?<![^\W\d_])(?:%s)(?![^\W\d_])" % "|".join(re.escape(w).replace(r"\ ", r"[\s_-]*") for w in words), re.I)
    reviewed = {x[:64] for x in open(listed)} if os.path.exists(listed) else set()
    found, seen = [], set()

    def look(where, path, text):
        for name, rule in rules.items():
            for m in rule.finditer(text):
                # Only the start is printed, and nothing for the private list: this output can end up in a public log.
                shown = "" if name.startswith("word") else f": {m.group(0)[:4]}…"
                found.append(f"{name} in {path} ({where}, line {text.count(chr(10), 0, m.start()) + 1}){shown}")

    for where, path, data in everything():
        key = (path, hashlib.sha256(data).hexdigest())
        if key in seen:
            continue
        seen.add(key)
        look(where, "a file name", path)
        if path.lower().endswith(IMAGE):
            if key[1] not in reviewed:
                found.append(f"image not looked at yet: {path} ({where})")
            found.extend(f"image carries metadata {m!r}: {path} ({where})" for m in METADATA if m in data[:65536] or m in data[-65536:])
            if not path.lower().endswith(".svg"):
                continue
        look(where, path, data.decode("utf-8", "replace"))
    log = git("log", "--all", "--format=%h%x00%an%x00%ae%x00%cn%x00%ce%x00%B%x01").decode()
    for entry in filter(None, (x.strip("\n") for x in log.split("\x01"))):
        sha, *rest = entry.split("\0")
        look(f"commit {sha}", "the commit data", "\n".join(rest))

    for line in sorted(set(found)):
        print("FOUND  " + line)
    print(f"{len(seen)} file versions checked, {len(set(found))} problems" + ("" if words else " (general rules only)"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
