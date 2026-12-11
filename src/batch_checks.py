"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """Median box base per class against REF_BASE: beyond 0.3 m AND more than 0.1 m off the other lots.
    The starter used 0.25 m with n >= 5 and no comparison with other lots; that flagged lo3 on 7 Pedestrians."""
    evidence, flag = {}, False
    medians = {name: {cls: statistics.median(v) for cls, v in by.items() if len(v) >= MIN_N}
               for name, by in BASES.items()}
    for cls, ref in REF_BASE.items():
        values = [base(b) for b in lot if b["label"] == cls]
        if len(values) < MIN_N:
            continue
        median = round(statistics.median(values), 3)
        others = [m[cls] for name, m in medians.items() if name != ctx.name and cls in m]
        p = statistics.median(others) if others else None
        evidence[f"median_base_{cls.lower()}"] = median
        evidence[f"n_{cls.lower()}"] = len(values)
        evidence[f"peer_{cls.lower()}"] = r3(p)
        if abs(median - ref) > 0.3 and p is not None and abs(median - p) > 0.1:
            flag = True
            evidence[f"ref_{cls.lower()}"] = ref
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


# ---- Group N01 lot rules (audit_plan.md). ----
# Every rule compares a lot with the median of the OTHER lots for the same class, because the same
# offset in every lot is a model error, not a lot error. A class needs MIN_N boxes to be judged.
# run() fills STATS for every lot before any lot rule runs; ctx.name is the lot being judged.

MIN_N = 8
STATS = {}
ECODE = {}
BASES = {}
E_TO_LOT = {"E1": "L-YAW", "E2": "L-Z", "E3": "L-SIZE", "E7": "L-XY"}


def angle_diff(a, b):
    """Smallest absolute difference between two yaws, in degrees (0–180)."""
    return math.degrees(abs((a - b + math.pi) % math.tau - math.pi))


def measure(boxes, ctx):
    """Per-class numbers of one lot: sizes, Table 4.3 share, base − ground, centre offset, reversed Cyclists."""
    out = {}
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        gaps, dxy, dz, wx, wy = [], [], [], [], []
        for b in group:
            ground = ctx.ground_z(b)
            if ground is not None:
                gaps.append(base(b) - ground)
            pts = ctx.points_in(b)
            if len(pts) >= 10:  # a centroid of a handful of points says little
                ox, oy = float(pts[:, 0].mean()) - b["x"], float(pts[:, 1].mean()) - b["y"]
                dxy.append(math.hypot(ox, oy))
                wx.append(ox)
                wy.append(oy)
                dz.append(float(pts[:, 2].mean()) - b["z"])
        row = {"n": len(group), "inside": inside / len(group),
               **{k: statistics.median(b[k] for b in group) for k in "lwh"},
               "n_gap": len(gaps), "gap": statistics.median(gaps) if gaps else None,
               "n_pts": len(dxy), "dxy": statistics.median(dxy) if dxy else None,
               "dz": statistics.median(dz) if dz else None,
               "wx": statistics.median(wx) if wx else None, "wy": statistics.median(wy) if wy else None}
        if cls == "Cyclist":
            pairs = []
            for b in group:
                cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
                if cars:
                    car = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
                    pairs.append(angle_diff(b["yaw"], car["yaw"]) > 135)
            row["n_pair"] = len(pairs)
            row["reversed"] = sum(pairs) / len(pairs) if pairs else None
        if cls == "Car":
            pairs = []
            for b in group:
                cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
                if cars:
                    car = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
                    pairs.append(angle_diff(b["yaw"], car["yaw"]) > 135)
            row["n_car_pair"] = len(pairs)
            row["car_reversed"] = sum(pairs) / len(pairs) if pairs else None
        out[cls] = row
    return out


def peer(name, cls, key):
    """Median of `key` for `cls` over the other lots that have enough boxes, or None."""
    values = [s[cls][key] for lot, s in STATS.items()
              if lot != name and cls in s and s[cls]["n"] >= MIN_N and s[cls].get(key) is not None]
    return statistics.median(values) if values else None


def r3(x):
    return None if x is None else round(x, 3)


def batch_rule_size(lot, ctx):
    """L-SIZE: a median l/w/h more than 10% off the other lots AND the Table 4.3 share 25 points lower."""
    evidence, flag = {}, False
    for cls, s in STATS[ctx.name].items():
        if s["n"] < MIN_N:
            continue
        ratios = {k: s[k] / p for k in "lwh" if (p := peer(ctx.name, cls, k))}
        p_inside = peer(ctx.name, cls, "inside")
        if not ratios or p_inside is None:
            continue
        key = cls.lower()
        evidence[f"{key}_lwh"] = [r3(s[k]) for k in "lwh"]
        evidence[f"{key}_ratio_vs_peers"] = {k: r3(v) for k, v in ratios.items()}
        evidence[f"{key}_inside_4_3"] = r3(s["inside"])
        evidence[f"{key}_peer_inside_4_3"] = r3(p_inside)
        evidence[f"n_{key}"] = s["n"]
        if any(abs(v - 1) > 0.10 for v in ratios.values()) and p_inside - s["inside"] >= 0.25:
            flag = True
            evidence.setdefault("classes", []).append(cls)
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_ground(lot, ctx):
    """L-Z: median (box base − local ground) beyond 0.3 m AND more than 0.1 m off the other lots."""
    evidence, flag = {}, False
    for cls, s in STATS[ctx.name].items():
        if s["n_gap"] < MIN_N:
            continue
        p = peer(ctx.name, cls, "gap")
        key = cls.lower()
        evidence[f"{key}_base_minus_ground"] = r3(s["gap"])
        evidence[f"{key}_peer"] = r3(p)
        evidence[f"n_{key}"] = s["n_gap"]
        if p is not None and abs(s["gap"]) > 0.3 and abs(s["gap"] - p) > 0.1:
            flag = True
            evidence.setdefault("classes", []).append(cls)
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_center(lot, ctx):
    """L-XY: the median signed offset (world x, y) from box centre to the centroid of its points is > 0.2 m
    AND more than 0.2 m away from the other lots' median offset. A shifted lot moves every box the same way.
    0.2 m, not 0.3: a shifted box only holds the overlapping part of the object, so a 0.4 m shift reads ~0.3 m.
    Car is evidence only: LiDAR sees the near side of a car, so its centroid sits 0.2–0.6 m off in every lot."""
    evidence, flag = {}, False
    for cls, s in STATS[ctx.name].items():
        if s["n_pts"] < MIN_N:
            continue
        px, py = peer(ctx.name, cls, "wx"), peer(ctx.name, cls, "wy")
        key = cls.lower()
        evidence[f"{key}_offset_xy"] = [r3(s["wx"]), r3(s["wy"])]
        evidence[f"{key}_peer_xy"] = [r3(px), r3(py)]
        evidence[f"{key}_offset_z"] = r3(s["dz"])
        evidence[f"n_{key}"] = s["n_pts"]
        if cls == "Car" or px is None:
            continue
        if math.hypot(s["wx"], s["wy"]) > 0.2 and math.hypot(s["wx"] - px, s["wy"] - py) > 0.2:
            flag = True
            evidence.setdefault("classes", []).append(cls)
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_reversed_cyclist(lot, ctx):
    """L-YAW sign: share of Cyclists > 135° off the nearest Car within 8 m, 30 points above the other lots.
    Only a sign: confirm on camera for at least 2 boxes before calling it a lot error."""
    s = STATS[ctx.name].get("Cyclist")
    if not s or s.get("reversed") is None or s["n_pair"] < MIN_N:
        return {"flag": False, "type": "L-NONE", "evidence": {}}
    p = peer(ctx.name, "Cyclist", "reversed")
    flag = p is not None and s["reversed"] - p >= 0.30
    evidence = {"cyclist_reversed_share": r3(s["reversed"]), "peer": r3(p), "n_pairs": s["n_pair"]}
    car = STATS[ctx.name].get("Car")
    if car and car.get("car_reversed") is not None:  # evidence only: oncoming traffic is normal
        evidence["car_vs_car_reversed_share"] = r3(car["car_reversed"])
        evidence["car_vs_car_peer"] = r3(peer(ctx.name, "Car", "car_reversed"))
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def batch_rule_ecode(lot, ctx):
    """Share of boxes per E code from the box rules; flag a code at ≥ 25% and ≥ 2× the other lots."""
    evidence, flagged = {}, []
    for code, share in sorted(ECODE[ctx.name].items()):
        others = [s.get(code, 0.0) for name, s in ECODE.items() if name != ctx.name]
        p = statistics.median(others) if others else 0.0
        evidence[f"{code}_share"] = r3(share)
        evidence[f"{code}_peer"] = r3(p)
        if share >= 0.25 and share >= 2 * p:
            flagged.append(code)
    evidence["flagged_codes"] = flagged
    kind = E_TO_LOT.get(flagged[0], "L-OTHER") if flagged else "L-NONE"
    return {"flag": bool(flagged), "type": kind, "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    loaded = {}
    STATS.clear(), ECODE.clear(), BASES.clear()
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        ctx.name = name
        loaded[name] = (boxes, ctx)
        coded = {}
        for box in boxes:
            for rule_name, rule in box_rules:
                codes = rule(box, ctx)
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name) for code in codes)
                for code in codes:
                    coded.setdefault(code, set()).add(id(box))
        STATS[name] = measure(boxes, ctx)
        ECODE[name] = {code: len(ids) / len(boxes) for code, ids in coded.items()} if boxes else {}
        BASES[name] = {}
        for b in boxes:
            BASES[name].setdefault(b["label"], []).append(base(b))
    for name, (boxes, ctx) in loaded.items():
        entries, quiet = [], []
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
            elif result.get("evidence"):
                quiet.append({"lot": name, "flag": False, "type": "L-NONE",
                              "evidence": result["evidence"], "rule": rule_name})
        # unflagged evidence first, flags last, the starter base rule last of all: a reader that keeps
        # one entry per lot (the starter tests do) still sees a flag and the base evidence
        report.extend(quiet + entries[::-1] or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": {}}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
