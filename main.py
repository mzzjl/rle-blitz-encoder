"""Fastest run-length encoder for one line of lowercase letters.

Reads the only file in /input and writes the encoding to the matching
file in /output.  Two paths, chosen from a cheap sample:

* No repeated letter anywhere: str.translate expands every letter
  ``x`` to ``x1`` in C, which is exactly the encoding.
* Otherwise: a single Python loop over the raw bytes, appending
  precomputed ``letter+count`` byte strings from a table, so the hot
  loop does no string formatting at all for runs up to 64 long.

A line that is one single run is answered directly after a C-speed
comparison, without walking every letter in Python.
"""

import os

# Precomputed encodings for every letter and run lengths 0..64.
# Indexing by the raw byte value keeps the hot loop free of arithmetic.
_TABLE = [None] * 123
for _c in range(97, 123):
    _letter = bytes([_c])
    _TABLE[_c] = [_letter + str(_n).encode() for _n in range(65)]

_SINGLE = [bytes([c]) for c in range(123)]

# Expansion table for the no-repeats path: a -> "a1", b -> "b1", ...
_EXPAND = {c: chr(c) + "1" for c in range(97, 123)}
_DOUBLES = tuple(ch * 2 for ch in "abcdefghijklmnopqrstuvwxyz")


def encode_loop(data):
    """Encode bytes by walking them once, appending table entries."""
    out = []
    append = out.append
    table = _TABLE
    prev = -1
    count = 0
    for c in data:
        if c == prev:
            count += 1
        else:
            if count:
                if count < 65:
                    append(table[prev][count])
                else:
                    append(_SINGLE[prev] + str(count).encode())
            prev = c
            count = 1
    if count:
        if count < 65:
            append(table[prev][count])
        else:
            append(_SINGLE[prev] + str(count).encode())
    return b"".join(out)


def encode(data):
    """Encode one line (no line ending) of lowercase letters."""
    if not data:
        return b""
    sample = data[:8192]
    # One single run?  The sample check is cheap; the full comparison
    # is a C memcmp, far faster than a Python walk over 900k letters.
    if sample == sample[:1] * len(sample):
        if data == data[:1] * len(data):
            return data[:1] + str(len(data)).encode()
    # No repeats in the sample: verify the whole line in C.  Each
    # "aa".."zz" membership test is a C substring search, and it
    # stops at the first double found.
    if not any(a == b for a, b in zip(sample, sample[1:])):
        text = data.decode()
        if not any(d in text for d in _DOUBLES):
            return text.translate(_EXPAND).encode()
    return encode_loop(data)


def main():
    names = os.listdir("/input")
    name = names[0]
    with open(os.path.join("/input", name), "rb") as fh:
        raw = fh.read()
    # Strip whatever line ending is present (LF, CR LF, or none).
    data = raw.rstrip(b"\r\n")
    result = encode(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", out_name), "wb") as fh:
        fh.write(result + b"\n")


if __name__ == "__main__":
    main()
