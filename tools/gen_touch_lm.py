#!/usr/bin/env python3
"""Generate letter trigram tables for IVOL dynamic key hit targets.

Input: AOSP ".combined" wordlists (lines " word=X,f=N,...").
Output: binary asset, header "IVLM" + alphabet size N (1 byte) + N^3 bytes.
Byte at [a*N*N + b*N + c] = round(-log2(P(c | a, b)) * 16), capped at 254.
Index 0 is the word boundary, 1..N-1 are the letters of the alphabet.
Smoothing: Witten-Bell interpolation trigram -> bigram -> unigram.

Usage: gen_touch_lm.py <lang> <wordlist.combined> <out.bin>
"""
import math
import re
import sys

ALPHABETS = {
    "ru": "абвгдежзийклмнопрстуфхцчшщъыьэюя",
    "en": "abcdefghijklmnopqrstuvwxyz",
}


def witten_bell(counts, lower):
    total = sum(counts)
    types = sum(1 for v in counts if v > 0)
    if total <= 0:
        return list(lower)
    return [(counts[c] + types * lower[c]) / (total + types) for c in range(len(counts))]


def main():
    lang, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
    letters = ALPHABETS[lang]
    idx = {ch: i + 1 for i, ch in enumerate(letters)}
    if lang == "ru":
        idx["ё"] = idx["е"]
    n = len(letters) + 1

    tri = [[0.0] * n for _ in range(n * n)]
    bi = [[0.0] * n for _ in range(n)]
    uni = [0.0] * n
    rx = re.compile(r"^ word=([^,]+),f=(\d+)")
    words = 0
    for line in open(src, encoding="utf-8"):
        m = rx.match(line)
        if not m or "not_a_word=true" in line:
            continue
        word = m.group(1).lower()
        if any(ch not in idx for ch in word):
            continue
        # AOSP frequencies are log-scaled (0..255); turn them back into counts.
        weight = 2.0 ** (int(m.group(2)) / 16.0)
        seq = [0, 0] + [idx[ch] for ch in word]
        for i in range(2, len(seq)):
            a, b, c = seq[i - 2], seq[i - 1], seq[i]
            tri[a * n + b][c] += weight
            bi[b][c] += weight
            uni[c] += weight
        words += 1

    # Targets are letters only; the boundary (index 0) is never a key.
    s = sum(uni[1:])
    p_uni = [0.0] + [(uni[c] + 1.0) / (s + n - 1) for c in range(1, n)]
    data = bytearray()
    for a in range(n):
        for b in range(n):
            p_bi = witten_bell([0.0] + bi[b][1:], p_uni)
            p_tri = witten_bell([0.0] + tri[a * n + b][1:], p_bi)
            data.append(255)
            for c in range(1, n):
                q = int(round(-math.log2(max(p_tri[c], 1e-12)) * 16))
                data.append(min(q, 254))
    with open(out, "wb") as f:
        f.write(b"IVLM")
        f.write(bytes([n]))
        f.write(bytes(data))
    print(lang, "words", words, "alphabet", n, "bytes", len(data) + 5)


if __name__ == "__main__":
    main()
