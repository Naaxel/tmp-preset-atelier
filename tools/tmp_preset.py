#!/usr/bin/env python3
"""Generate a Fender Tone Master Pro .preset file from a simple JSON recipe.

Format (from the open-source TMP Companion project, MIT, firmware 1.8.58):
a .preset file is the preset's compact JSON XOR'd with the repeating key "JLD".
Import it with Fender Pro Control (desktop); it lands in the first empty slot.

Usage:
  python3 tmp_preset.py recipe.json [out.preset]   # build
  python3 tmp_preset.py --decode some.preset       # print the JSON of a .preset

Recipe:
{
  "name": "Mon preset",                 # max ~16 chars shown on the unit
  "bpm": 120,
  "level": 0.8,                          # preset volume 0..1
  "chain": [                             # series path, in order
    {"id": "ACD_TubeScreamer", "params": {"overdrive": 0.3}, "on": true, "switch": "DRIVE"},
    ...
  ]
}
"switch" (optional) puts the block on an on/off footswitch with that label.
Cabinet blocks get nodeId "cab1", "cab2" like the unit does for ACD_CabSimTMS.
"""
import json, sys, time, uuid

XOR_KEY = b"JLD"

def xor_jld(data: bytes) -> bytes:
    return bytes(b ^ XOR_KEY[i % 3] for i, b in enumerate(data))

POST_TYPES = ("Delay", "Reverb", "Spring", "Plate", "Hall", "Trem", "Vibe", "Chorus",
              "Flanger", "Phaser", "Boost", "EQ", "Compressor", "HighLowPass")

def node(block, cab_count):
    fid = block["id"]
    params = {"bypass": not block.get("on", True),
              "bypassType": "Post" if any(t in fid for t in POST_TYPES) else "Pre"}
    params.update(block.get("params", {}))
    if fid == "ACD_CabSimTMS":
        nid = f"cab{cab_count}"
    else:
        nid = block.get("nodeId", fid)
    return {"FenderId": fid, "dspUnitParameters": params, "nodeId": nid, "nodeType": "dspUnit"}

def build(recipe):
    nodes, cabs = [], 0
    for b in recipe["chain"]:
        if b["id"] == "ACD_CabSimTMS":
            cabs += 1
        nodes.append(node(b, cabs))
    ftsw = [[] for _ in range(20)]
    slot = 1   # row 0 is left empty like the factory/fixture presets
    colors = [13, 9, 1, 4, 6, 11]
    for b, n in zip(recipe["chain"], nodes):
        if b.get("switch") and slot < 10:
            ftsw[slot] = [{"colorA": colors[(slot - 1) % len(colors)], "colorB": 0,
                           "customLabel": b["switch"][:8], "func": "on-off",
                           "isActive": b.get("on", True), "linkGroup": 0,
                           "nodes": [{"groupId": "G1", "nodeId": n["nodeId"]}], "switchType": 0}]
            slot += 1
    mix = {"levelA": 0.5, "levelB": 0.5, "mainLevel": 1.0, "panA": 0.5, "panB": 0.5, "toneA": 0.5, "toneB": 0.5}
    split = {"balanceA": 0.5, "balanceB": 0.5, "enableXover": False, "levelA": 1.0, "levelB": 1.0, "xoverFreq": 1000.0}
    out = {"headphones": True, "out1": True, "out2": True}
    now = int(time.time())
    return {
        "ampControl": {"ampControl1": False, "ampControl2": False},
        "audioGraph": {
            "guitarNodes": {"G1": nodes, **{f"G{i}": [] for i in range(2, 8)}},
            "micNodes": {f"M{i}": [] for i in range(1, 5)},
            "presetLevel": float(recipe.get("level", 0.8)),
            "spillover": True,
            "splitMix": {"mixPoints": [{"nodeId": f"mix{i}", "parameters": dict(mix)} for i in (1, 2, 3)],
                         "splitPoints": [{"nodeId": f"split{i}", "parameters": dict(split)} for i in (1, 2, 3)]},
            "template": "gtrSeries"},
        "bpm": float(recipe.get("bpm", 120)),
        "exp": {"exp1": None, "exp2": None, "midiExp1": None, "midiExp2": None, "toe": []},
        "expAutoOffTime": 300.0,
        "ftsw": ftsw,
        "fxLoop": {"fxLoop1Bypassed": False, "fxLoop1Enabled": False, "fxLoop2Bypassed": False, "fxLoop2Enabled": False},
        "info": {"author": str(uuid.uuid4()), "created_at": now, "displayName": recipe["name"][:16],
                 "preset_id": str(uuid.uuid4()), "product_id": "tmStomp", "source_id": "",
                 "timestamp": now, "version": str(recipe.get("version", "5.0"))},
        "inputImpedanceMode": "auto",
        "lastLoadedScene": 8,
        "onLoadMidiMsgs": None,
        "outputMixerSettings": {"USB12Input": dict(out), "comboOutput": dict(out), "instrumentOutput": dict(out)},
        "presetFootswitchColorActive": 3,
        "presetFootswitchColorInactive": 19,
        "scenes": [],
    }

def main():
    if sys.argv[1] == "--decode":
        print(json.dumps(json.loads(xor_jld(open(sys.argv[2], "rb").read())), indent=2))
        return
    recipe = json.load(open(sys.argv[1], encoding="utf-8"))
    body = json.dumps(build(recipe), separators=(",", ":"), ensure_ascii=False).encode()
    path = sys.argv[2] if len(sys.argv) > 2 else recipe["name"].replace(" ", "_") + ".preset"
    open(path, "wb").write(xor_jld(body))
    print("écrit", path, len(body), "octets")

if __name__ == "__main__":
    main()
