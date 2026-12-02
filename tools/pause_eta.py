#!/usr/bin/env python3
"""Time left until the next pause (M600 / PAUSE / M601), for forum topic 44522.

Snapmaker Orca already writes the remaining print time into the G-code as `M73 P<pct> R<min>`.
The time to the next pause is the remaining time now minus the remaining time at that pause,
so this script adds `M117 Next pause in N min` after each M73 where that number changes, and
`M117 Last pause done` after the last pause.

Where it shows: M117 goes to `display_status.message` (the U1 includes fluidd.cfg, which enables
[display_status]), so Fluidd/Mainsail and any Moonraker client show it. The U1 touchscreen app
(/usr/bin/gui) is closed source and does not show M117 today (forum 44602).

Snapmaker Orca / OrcaSlicer: Others > Post-processing scripts, add
    python3 /path/to/pause_eta.py
The slicer passes the G-code path and the file is edited in place. Running it twice adds nothing.
"""
import re
import sys

M73 = re.compile(r"^\s*M73\b[^;]*\bR(\d+)", re.I)
PAUSE = re.compile(r"^\s*(M600|M601|PAUSE)(?![0-9A-Z_])", re.I)
TAG = "; pause_eta"


def add_eta(lines):
    if any(TAG in line for line in lines):
        return list(lines)
    # remaining minutes at the last M73 before each pause
    pauses, last_r = [], None
    for line in lines:
        m = M73.match(line)
        if m:
            last_r = int(m.group(1))
        elif PAUSE.match(line):
            pauses.append(last_r)  # None: pause before any M73, nothing to count from
    if not pauses:
        return list(lines)
    out, shown, nxt = [], None, 0
    for line in lines:
        out.append(line)
        if PAUSE.match(line) and nxt < len(pauses):
            nxt += 1
            if nxt == len(pauses):
                out.append("M117 Last pause done %s\n" % TAG)
            shown = None
            continue
        m = M73.match(line)
        if m and nxt < len(pauses) and pauses[nxt] is not None:
            left = max(int(m.group(1)) - pauses[nxt], 0)
            if left != shown:
                out.append("M117 Next pause in %d min %s\n" % (left, TAG))
                shown = left
    return out


def main(path):
    with open(path) as f:
        lines = f.readlines()
    new = add_eta(lines)
    with open(path, "w") as f:
        f.writelines(new)
    print("pause_eta: %d M117 added to %s" % (len(new) - len(lines), path))


if __name__ == "__main__":
    main(sys.argv[1])
