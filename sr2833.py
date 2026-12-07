#!/usr/bin/env python3
"""Name SR-2833CCT button presses. Usage: rtl_433 -R 0 -c sr2833.conf -F json | python3 sr2833.py
Self-check: python3 sr2833.py --test"""
import json, sys, time

levels = {}

def name(hexdata):
    if len(hexdata) < 20: return None
    b = bytes.fromhex(hexdata[:20])
    if b[0] != 0x55 or sum(b[4:9]) % 256 != b[9]: return None
    mask, kind, key, val = b[5:9]
    zone = "all zones" if mask == 0xff else "zone " + "+".join(str(i + 1) for i in range(8) if mask >> i & 1)
    if kind == 8 and key in (0x33, 0x36):
        what, top = ("brightness", 0x40) if key == 0x33 else ("color (0 cold, 100 warm)", 0x20)
        return f"{zone} {what} {round(100 * val / top)}"
    if kind != 2: return f"{zone} unknown type {kind:02x}"
    if key == 0x12: return f"{zone} power " + {0xa9: "off", 0xab: "on"}.get(val, f"{val:02x}")
    if 0x0c <= key <= 0x0f: return f"number {key - 0x0b} " + ("on" if val == 0x74 + 3 * key + 1 else "off")
    if key in (0x4e, 0x4f): return f"{zone} " + ("play" if key == 0x4e else "pause")
    if key == 0x14: return "scene save" if val == 0xb1 else "scene recall"
    if key == 0x0a: return None  # sent alongside every S press
    return f"{zone} unknown key {key:02x} value {val:02x}"

if "--test" in sys.argv:  # address bytes zeroed
    for h, want in (("55000000ba010212a978", "zone 1 power off"), ("550000000104020e9fb4", "number 3 on"),
                    ("55000000aa0408361602", "zone 3 color (0 cold, 100 warm) 69"), ("5500000001ff0214b1c7", "scene save"),
                    ("550000002a0908333aa8", "zone 1+4 brightness 91"), ("55000000ba010212a979", None), ("5500", None)):
        assert name(h) == want, (h, name(h))
    sys.exit(print("ok"))

last, seen = None, 0
for line in sys.stdin:
    if not line.startswith("{"): continue
    for row in json.loads(line).get("rows", []):
        data, now = row["data"][:20], time.time()
        repeat, last, seen = data == last and now - seen < 1.5, data, now  # each press is sent several times
        text = None if repeat else name(data)
        if text: print(text, flush=True)
