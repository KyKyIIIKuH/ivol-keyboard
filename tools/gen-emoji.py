#!/usr/bin/env python3
"""IVOL: regenerate the emoji keyboard lists from the official Unicode emoji-test.txt.

Telegram-like categories and order, fully-qualified emoji only, no skin-tone variants.
Usage: curl -sSfL https://unicode.org/Public/emoji/latest/emoji-test.txt -o /tmp/emoji-test.txt
       python3 tools/gen-emoji.py /tmp/emoji-test.txt
Missing glyphs are hidden at runtime (KeyboardBuilder checks Paint.hasGlyph).
"""
import re
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "/tmp/emoji-test.txt"
XML = "app/src/main/res/values-v19/emoji-categories.xml"

GROUP_TO_ARRAY = {
    "Smileys & Emotion": "emoji_eight_smiley_people",
    "People & Body": "emoji_eight_smiley_people",
    "Animals & Nature": "emoji_eight_animals_nature",
    "Food & Drink": "emoji_eight_food_drink",
    "Activities": "emoji_eight_activity",
    "Travel & Places": "emoji_eight_travel_places",
    "Objects": "emoji_eight_objects",
    "Symbols": "emoji_eight_symbols",
    "Flags": "emoji_eight_flags",
}
SKIN = set(range(0x1F3FB, 0x1F400))

arrays = {name: [] for name in GROUP_TO_ARRAY.values()}
group = None
version = "?"
for line in open(SRC, encoding="utf-8"):
    if line.startswith("# Version:"):
        version = line.split(":", 1)[1].strip()
    if line.startswith("# group:"):
        group = line.split(":", 1)[1].strip()
        continue
    if not line.strip() or line.startswith("#") or group not in GROUP_TO_ARRAY:
        continue
    codes, rest = line.split(";", 1)
    if not rest.strip().startswith("fully-qualified"):
        continue
    cps = [int(c, 16) for c in codes.split()]
    if any(c in SKIN for c in cps):
        continue
    arrays[GROUP_TO_ARRAY[group]].append(",".join("%x" % c for c in cps))

xml = open(XML, encoding="utf-8").read()
for name, items in arrays.items():
    body = "".join("        <item>%s</item>\n" % i for i in items)
    pattern = re.compile(r'(<array\s+name="%s"\s+format="string"\s*>\n)(.*?)(\s*</array>)' % re.escape(name), re.S)
    xml, n = pattern.subn(lambda m: m.group(1) + body.rstrip("\n") + m.group(3), xml, count=1)
    if n != 1:
        sys.exit("array not found: " + name)
    print(name, len(items))
open(XML, "w", encoding="utf-8").write(xml)
print("emoji version", version)
