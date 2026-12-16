#!/usr/bin/env python3
"""Check YTLite localization files against en.lproj and the LOC() keys in code.

Exit code 1 when a problem is found, so it can run in CI.
Usage: python3 scripts/check_localization.py [--warn-only]
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNDLE = os.path.join(ROOT, "layout", "Library", "Application Support", "YTLite.bundle")
ENTRY = re.compile(r'^\s*"((?:[^"\\]|\\.)+)"\s*=\s*"((?:[^"\\]|\\.)*)"\s*;\s*(?://.*)?$')
LOC = re.compile(r'LOC\(@"((?:[^"\\]|\\.)+)"\)')
FMT = re.compile(r'%(?:\d+\$)?[@dDuUxXoOfeEgGcCsSpaAF]|%l[dDuUxX]|%ld|%lu|%lld|%llu')


def parse(path):
    entries, errors = {}, []
    in_comment = False
    with open(path, encoding="utf-8") as f:
        for no, raw in enumerate(f, 1):
            line = raw.strip()
            if in_comment:
                if "*/" in line:
                    in_comment = False
                    line = line.split("*/", 1)[1].strip()
                else:
                    continue
            if line.startswith("/*"):
                if "*/" not in line:
                    in_comment = True
                continue
            if not line or line.startswith("//"):
                continue
            m = ENTRY.match(line)
            if not m:
                errors.append(f"line {no}: cannot parse: {line[:80]}")
                continue
            key, value = m.groups()
            if key in entries:
                errors.append(f"line {no}: duplicate key \"{key}\"")
            entries[key] = value
    return entries, errors


def code_keys():
    keys = set()
    for path in glob.glob(os.path.join(ROOT, "*.x")) + glob.glob(os.path.join(ROOT, "Utils", "*.m")):
        with open(path, encoding="utf-8") as f:
            keys.update(LOC.findall(f.read()))
    return keys


def main():
    warn_only = "--warn-only" in sys.argv
    langs = sorted(glob.glob(os.path.join(BUNDLE, "*.lproj")))
    data = {}
    problems = 0
    for d in langs:
        lang = os.path.basename(d)[: -len(".lproj")]
        entries, errors = parse(os.path.join(d, "Localizable.strings"))
        data[lang] = entries
        for e in errors:
            print(f"[{lang}] syntax: {e}")
            problems += 1

    en = data.get("en", {})
    used = code_keys()
    for k in sorted(used - set(en)):
        print(f"[en] key used in code but missing: \"{k}\"")
        problems += 1

    for lang, entries in data.items():
        if lang == "en":
            continue
        missing = sorted(set(en) - set(entries))
        stale = sorted(k for k in set(entries) - set(en) if k not in used)
        for k in missing:
            print(f"[{lang}] missing: \"{k}\"")
        for k in stale:
            print(f"[{lang}] stale (not in en, not in code): \"{k}\"")
        for k in sorted(set(en) & set(entries)):
            if sorted(FMT.findall(en[k])) != sorted(FMT.findall(entries[k])):
                print(f"[{lang}] format specifiers differ for \"{k}\": en={FMT.findall(en[k])} {lang}={FMT.findall(entries[k])}")
                problems += 1
        problems += len(missing) + len(stale)

    print(f"\n{len(data)} languages, {len(en)} keys in en, {len(used)} keys used in code, {problems} problem(s)")
    return 0 if (problems == 0 or warn_only) else 1


if __name__ == "__main__":
    sys.exit(main())
