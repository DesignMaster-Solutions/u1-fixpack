# U1 Fix Pack

**Community voting is open until 3 January 2027, 23:59 UTC.** If this tool is useful to you, you can vote for it (card #44036) in the [Cash Fund gallery](https://app.easypromosapp.com/gallery/3055899/426629). One ballot per person, 10 different projects, email confirmation required.

U1 owners lose prints or cannot tell which fan or filament setting the firmware will use.
I reproduce those reports, test fixes and document workarounds on Snapmaker's own
firmware code (`Snapmaker/u1-klipper`), with no printer on the desk.

Entered in the Snapmaker Innovation Fund, Phase 2:
[U1 Fix Pack on the Snapmaker forum](https://forum.snapmaker.com/t/44036). If you
try a patch on a physical U1, please report it there or in an issue here, either way.

**27 Dec: a U1 owner ran one of these fixes on his printer, and it picked his own calibrated presets.**
[OrcaSlicer#1323](https://github.com/Snapmaker/OrcaSlicer/pull/1323) makes Sync Filament Information use your own preset when it is
named like the spool the printer reports. svenwingartz-delphi1507 put the
[Windows build](https://github.com/DesignMaster-Solutions/OrcaSlicer/actions/runs/52014154566) on his U1 (paxx12 firmware, Spoolman,
SpoolLink), set all four slots to Generic ABS and synced: slot 1 came back as his `SUNLU PLA+` and slots 2 to 4 as his
`SUNLU PETG @U1 0.4 nozzle`, with his 240/235 °C nozzle temperatures kept. On stock 2.4.3 the same four spools had stayed on Generic
presets. His words: ["works on my actual Snapmaker U1"](https://github.com/Snapmaker/OrcaSlicer/pull/1323#issuecomment-8126194786) and
"This is exactly what I needed to use my calibrated filament profiles automatically." The test is his, not mine: I have no U1.
He sent no print and did not test a Snapmaker-branded spool or a spool with no matching preset. The pull request is open, not merged.

**20 Dec: the six firmware patches, retested on firmware 2.2.0.**
Snapmaker released 2.2.0 on 16 December. The bugs these patches address are still in it: every stock run still fails
and every patched run passes, with no change to the patches. "Move out of range" after a skipped object stops at the same
`53.641 445.274 7.000`, and the part fan still switches 4366 ms early going on and 4266 ms early going off; with the
patch the fan is 10 ms from the move. Run in the simulator, not on a printer.
[CI run](https://github.com/DesignMaster-Solutions/u1-fixpack/actions/runs/50585020158),
[evidence](docs/evidence/2.2.0/), [download v1.2.0](https://github.com/DesignMaster-Solutions/u1-fixpack/releases/tag/v1.2.0).

**17 Dec: Snapmaker Orca 2.5.0-alpha is out, and its release notes credit this work.**
Bug fix 36 thanks @alandebortolo for [#1237](https://github.com/Snapmaker/OrcaSlicer/pull/1237), which repaired Snapmaker's macOS builds.
I ran the same files on the official 2.4.2 and 2.5.0-alpha: the Windows 3MF export crash is gone, while OpenSCAD colors,
the missing first prime tower layer and the unnamed too-long path are still there.
[Results, and a script that checks your own install](docs/orca-2.5.0-alpha-status.md).

**14 Dec: Snapmaker's maintainer checked three of these fixes and has the proof they asked for.**
After reading the before/after runs they had requested, [gushanji](https://github.com/gushanji) wrote on each pull request:

| Fix | What the U1 owner gets | Maintainer's words, 14 Dec 2026 |
|---|---|---|
| [#1226](https://github.com/Snapmaker/OrcaSlicer/pull/1226) | Command-line 3MF export on Windows stops crashing (0xC0000005) and carries its thumbnails | ["The Windows A/B you ran reaches the render path and is the verification that counts"](https://github.com/Snapmaker/OrcaSlicer/pull/1226#issuecomment-7695348467) |
| [#1230](https://github.com/Snapmaker/OrcaSlicer/pull/1230) | A preference that stops the jump to the Device tab after sending a print | ["both paths check out on the same build"](https://github.com/Snapmaker/OrcaSlicer/pull/1230#issuecomment-7695188854) |
| [#1233](https://github.com/Snapmaker/OrcaSlicer/pull/1233) | A too-long Windows path is named, with how much to shorten it, before slicing | ["all three match what the fix intends"](https://github.com/Snapmaker/OrcaSlicer/pull/1233#issuecomment-7695307531) |

On all three they added that the team "will judge internally and, if it fits, schedule the merge".
They are still open, not merged. Three other pull requests are already [merged](#where-the-fixes-stand-upstream-17-dec-2026).

**16 Dec: the follow-up the maintainer said "would be welcome" is up as [#1299](https://github.com/Snapmaker/OrcaSlicer/pull/1299).**
Anyone who runs the slicer from scripts on a Linux server without a desktop got 3MF files with no preview picture.
The same export test fails under `xvfb-run` with #1226 alone and passes with #1299: four preview images in each of two exports.
It is open, not merged or reviewed yet. The Flatpak build was not tried, and the crash under WSLg's own compositor remains.

**12 Dec: a U1 owner's top-cover question, now reproducible here.** rcthomps wanted
ten minutes of exhaust after an ASA/PA print and asked whether the workaround also
works in regular OrcaSlicer with a send plugin. The [case report and replay](docs/evidence/top-cover-20261212/README.md)
connect his [question](https://forum.snapmaker.com/t/44688/3) and
[follow-up](https://forum.snapmaker.com/t/44688/5) to the firmware output and eight
Set & Send compatibility checks. Auto preserves the end line; choosing a mode
manually or turning Top Cover off removes it. This is an offline-tested workaround,
not a firmware patch, a measured ventilation benefit or a confirmed print on his U1.
**Update:** the owner tried it and the exhaust kept running; the filament preset's air
filtration option adds `M106 P3 S178` after `PRINT_END`. The report has the corrected
diagnosis. **13 Dec:** after unticking that option and re-slicing, the owner
replied [“That worked, thanks for your help.”](https://forum.snapmaker.com/t/44688/11),
his own report from his U1, not a measurement of mine.
It supports the Fund's **U1 Ecosystem Contribution** criterion. The owner's
report is one physical-U1 result for a slicer-setting workaround; it is not a
validation of the firmware patches below, which still lack a physical run.

Demo video, 2.5 minutes (real firmware output from `docs/evidence/`, synthetic voice; script in
`video/demo.json`): https://youtu.be/l4DPZVQN-wA ([mp4](https://designmaster-solutions.github.io/u1-fixpack/demo.mp4))

Each bug in this pack gets three things:

1. **A reproduction that fails on the shipped firmware.** The test runs
   Snapmaker's own u1-klipper (pinned commit `93cb12f`, firmware 2.0.0) in
   Klipper batch mode with the U1's shipped `printer.cfg` and `fluidd.cfg`, and
   asserts what the firmware actually does, from its own output.
2. **The smallest patch that fixes it**, as a `.patch` file against `93cb12f`.
3. **The same test passing with the patch**, in CI on every push.

The patches are offered upstream as pull requests, and are small enough to apply
on top of custom firmware builds.

<!-- forum posts link to this older anchor; keep it when the date below changes -->
<a id="where-the-fixes-stand-upstream-3-dec-2026"></a>

## Where the fixes stand upstream (17 Dec 2026)

Pull requests opened from this work in Snapmaker's repos, counted with `gh pr list --author`:

| Repo | Opened | Merged | Open | Closed |
|---|---|---|---|---|
| [Snapmaker/OrcaSlicer](https://github.com/Snapmaker/OrcaSlicer/pulls?q=author%3Aalandebortolo) | 56 | 3 | 46 | 7 |
| [Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper/pulls?q=author%3Aalandebortolo) | 9 | 0 | 9 | 0 |
| [Snapmaker/u1-moonraker](https://github.com/Snapmaker/u1-moonraker/pulls?q=author%3Aalandebortolo) | 4 | 0 | 4 | 0 |
| [Snapmaker/snapmaker-profiles](https://github.com/Snapmaker/snapmaker-profiles/pulls?q=author%3Aalandebortolo) | 2 | 0 | 2 | 0 |

Accepted so far:

- [OrcaSlicer#1322](https://github.com/Snapmaker/OrcaSlicer/pull/1322), OpenSCAD 3MF colors
  land on the right filaments. Reported by an owner in [forum 44604](https://forum.snapmaker.com/t/44604);
  the cause was read in `bbs_3mf.cpp` with a real OpenSCAD export, which ships in the PR as a test file.
  A Snapmaker maintainer asked for it against a branch they made for internal testing
  (`fix-3mf-colorgroup-pindex`) and merged it there on 3 Dec 2026. It is not in Snapmaker Orca
  `main` or a release yet ([still missing in 2.5.0-alpha](docs/orca-2.5.0-alpha-status.md)). On 4 Dec the reporter sent two exports of his own model
  ([comment](https://github.com/Snapmaker/OrcaSlicer/pull/1322#issuecomment-7401349855)), loaded on the
  merged head 52a07a1 and on the official 2.4.2: with one part per color, 2.4.2 puts all 4 parts on
  filament 1 and the fix puts them on filaments 1, 2, 3, 4. With every color in one part (color per
  triangle) the fix still gives filament 1 to the whole part. That case is now
  [OrcaSlicer#1330](https://github.com/Snapmaker/OrcaSlicer/pull/1330) (merged into the same branch on 7 Dec 2026):
  each triangle keeps its OpenSCAD color as paint, the part takes the majority color. On his one-part
  export the part lands on filament 2 (green) with the white, yellow and brown triangles painted 2, 3
  and 4; the separate-parts export is unchanged. Built (Release, WSL) and tested: `ctest` 5/5, the new
  tests fail on the #1322 code. The two review points (filaments 18 and up lost their color, a per-triangle
  buffer allocated for meshes with no colors) were fixed in b2d1a56 with a 20-color test file that fails
  4 of 13 checks before the fix. The maintainer who merged it
  ([comment](https://github.com/Snapmaker/OrcaSlicer/pull/1330#issuecomment-7474868715)) checked the paint encoding
  against `TriangleSelector::serialize()`, including filaments past 17, took it as their base ("We'll take this as the base"),
  moved the remaining support work to their internal team and wrote: "This is a real improvement for OpenSCAD users."
- [OrcaSlicer#1237](https://github.com/Snapmaker/OrcaSlicer/pull/1237), macOS CI: the deps build
  unlinks Homebrew's zstd instead of uninstalling it, which had broken every macOS run without a
  deps cache. Merged into `main` on 30 Nov 2026 and credited in the 2.5.0-alpha release notes.

Closed without a merge: [#1223](https://github.com/Snapmaker/OrcaSlicer/pull/1223) and
[#1295](https://github.com/Snapmaker/OrcaSlicer/pull/1295) duplicated earlier pull requests (#1142, #1280);
[#1228](https://github.com/Snapmaker/OrcaSlicer/pull/1228) lost to a better approach (#1146);
[#1150](https://github.com/Snapmaker/OrcaSlicer/pull/1150) was overtaken by 2.4.2, which fixes the same bug another way;
[#1235](https://github.com/Snapmaker/OrcaSlicer/pull/1235), [#1286](https://github.com/Snapmaker/OrcaSlicer/pull/1286) and
[#1308](https://github.com/Snapmaker/OrcaSlicer/pull/1308) were overtaken by 2.5.0-alpha in the same way.

Open is not accepted: each open PR states in its own Limits what was compiled, tested and not tried
on a printer.

Added 5 Dec 2026, still open. [OrcaSlicer#1317](https://github.com/Snapmaker/OrcaSlicer/issues/1317)
(cpearman2536, Snapmaker Orca 2.4.2 on Windows, U1 0.4 mm): Sync Filament Information assigns
Generic PETG. The Device tab shows the third-party RFID tag (Elegoo PETG Pro, programmed with
SpoolPainter). Direct Override and Match Mapping both do it, and syncing again after picking the
branded preset by hand puts Generic back. A custom preset whose name matches the Device tab did
not change that. [OrcaSlicer#1323](https://github.com/Snapmaker/OrcaSlicer/pull/1323) matches the
user's compatible preset by that base name after the system preset and before Generic; a system
preset still wins when both exist. On the move-only commit 7d629bf the new case fails
(`Generic PETG @U1 0.4 nozzle` instead of `Elegoo PETG Pro @U1`). On head 452e520, Ubuntu 24.04
WSL Release against upstream/main 5e55489d, build rc=0 and `ctest` `RFID|Generic stays exact|3mf`
is 4/4, including `Synced RFID filament picks the user's preset before Generic`. Not run on a U1
with a third-party RFID tag. Recorded on the PR on 3 Dec 2026.

Added 24 Dec 2026: a [Windows build of v2.4.3 plus only #1323](https://github.com/DesignMaster-Solutions/OrcaSlicer/actions/runs/51486243693)
is available (Artifacts at the bottom of the page, GitHub sign-in needed). The portable was opened on Windows 11 up to the
first-run setup wizard. The fix was not exercised inside that build, and it was not run against a U1. The PR is still waiting for review.

Added 26 Dec 2026: a third U1 owner (svenwingartz-delphi1507, Windows, paxx12 firmware with Spoolman and SpoolLink) read
`resolve_filament_preset()` in v2.4.1 and v2.4.3, found the system-only filter and asked for this build to test on his U1
([comment](https://github.com/Snapmaker/OrcaSlicer/pull/1323#issuecomment-8100798329)). His spools report `Sunlu PLA+` and
`Sunlu PETG`, and that shows a limit of #1323 as it stands: the filament library ships `SUNLU PLA+ @System` and
`SUNLU PETG @System`, and a system preset with the same base name is still tried before the user's own. Said on the PR
([reply](https://github.com/Snapmaker/OrcaSlicer/pull/1323#issuecomment-8101908481)).

Updated 26 Dec 2026, later the same day: he ran stock Snapmaker Orca 2.4.3 on his U1 and posted the table and four screenshots
([comment](https://github.com/Snapmaker/OrcaSlicer/pull/1323#issuecomment-8103461992)). With the printer reporting Sunlu PLA+,
PETG, PETG, PETG, Direct Override left slot 1 on the preset it already had (`Generic PLA` in one test, `Generic PETG` in the other), and "neither of my custom SUNLU presets
was selected". He asked for "compatible exact-name user presets to take precedence". #1323 now does that in the narrow form:
the user's preset wins over a filament library preset of the same name and still loses to a printer vendor's own
(commits e386175 and 1f20121, [reply](https://github.com/Snapmaker/OrcaSlicer/pull/1323#issuecomment-8104601881)). His table also
contradicts what I had read in the source: the library preset did not take his PETG slots on stock, and I do not know why.
A [Windows build with the new order](https://github.com/DesignMaster-Solutions/OrcaSlicer/actions/runs/52014154566) was started for him.
Run so far: the matching file and its tests compiled on macOS against stand-in headers (the new case fails before, 9 of 9 checks pass after).
Not done: the full Linux build and ctest, and any run on a U1.

Added 27 Dec 2026: both are done now. The full Linux build of 1f20121 passes the three filament sync tests in the real tree, and
the test-only commit e386175 fails on the new case, as it should (both on 26 Dec, in the same reply). On 27 Dec he ran the Windows
build on his U1 and posted two tables and eight photos
([comment](https://github.com/Snapmaker/OrcaSlicer/pull/1323#issuecomment-8126194786)). Direct Override, all four slots set to
`Generic ABS` beforehand: `SUNLU PLA+` in slot 1 and `SUNLU PETG @U1 0.4 nozzle` in slots 2 to 4, "my own calibrated user preset,
not Generic PETG or the shared library preset". Match Mapping selected the same presets once he paired the slots 1 to 1; the
dialog's first pairing put a PETG spool on the PLA+ slot, and this PR does not touch that pairing. His own limits: "No test print
was sent" and "I did not test the original printer-vendor preset priority or the no-match fallback". Those two and a third-party
RFID tag (the #1317 report) are still covered by unit tests only
([reply](https://github.com/Snapmaker/OrcaSlicer/pull/1323#issuecomment-8130171475)).

Added 6 Dec 2026: a second U1 owner on #1317 (sym0nd0, Snapmaker Orca 2.4.2, firmware
v2.0.0-paxx12-24, Spoolman v0.27.1) sees the Device tab and Spoolman name the spool correctly,
and Sync Filament Information leaves the slot on another of their own presets (`123-3D ASA`).
Reading `main`, the sync loop in `Plater.cpp` only calls `set_filament_preset()` when
`resolve_filament_preset()` finds a system preset by name or a system `Generic <type>`; with no
match the slot keeps the preset it had. I asked for the Device tab name and type on the issue
([comment](https://github.com/Snapmaker/OrcaSlicer/issues/1317#issuecomment-7459149985)) to
confirm which case it is. Not reproduced here.

Added 8 Dec 2026: sym0nd0's answer settled the second case. Moonraker sends vendor `Generic`, type
`PLA` for both slots ([comment](https://github.com/Snapmaker/OrcaSlicer/issues/1317#issuecomment-7525873196));
the Spoolman names never reach the sync, so #1323 does not apply here. Their test
([comment](https://github.com/Snapmaker/OrcaSlicer/issues/1317#issuecomment-7528136497)): on the stock
U1 printer both slots sync as `Generic PLA`; on their own printer preset ("Dragon") both go back to
`123-3D ASA`. The cause is a user printer preset that does not inherit from the system U1 printer,
so no system filament preset is compatible and the slot keeps its old preset while the app says
"successfully synced". [OrcaSlicer#1345](https://github.com/Snapmaker/OrcaSlicer/pull/1345) (open)
logs each unmatched slot and replaces that message with a warning that lists the slots and points at
the printer preset's inheritance. Built on Ubuntu 24.04 WSL against upstream/main 5e55489d, rc=0; no
unit test (GUI handler), warning not yet seen on screen, not run against a U1.

## Bugs in scope

| Issue | What U1 owners see | Status |
|---|---|---|
| [u1-klipper#22](https://github.com/Snapmaker/u1-klipper/issues/22) | Skip an object, then pause or change tool: the next E-only move carries the skipped object's XY, so Resume fails with "Move out of range" or the prime in the chute drags the head across the bed | patched; red on 93cb12f and 7ac453b, green with the patch, 3 mutants red, in a full print with the real Pause/Resume macros and with the U1 tool-change sequence (`tests/test_issue22.py`, 4 cases; the tool-change one is abehrman's report of two failed prints on stock 2.0.0.205); the two print files he lost replayed unmodified through the firmware (`tests/issue22/replay_real.py`, `docs/evidence/issue-22/real-print-*.txt`): stock reproduces both faults on 93cb12f and 7ac453b, the same Y 337.635 rejection and the same stray target X28.113 Y202.421, patched prints both to the end; upstream draft PR [#24](https://github.com/Snapmaker/u1-klipper/pull/24) |
| found with [U1 Dry Run](https://github.com/DesignMaster-Solutions/u1-dryrun) on the second #22 file, no upstream issue yet | Skip an object: the first travel after it starts from where the head really is, and the slicer's 0.4 mm ramped lift is stretched over the whole distance, so the nozzle crosses finished parts almost at print height (8 such travels on that file, with or without the #22 patch) | patched by `patches/0022b-exclude-object-lift-before-travel.patch` on top of the #22 patch: lift where the head is, then travel; `tests/test_issue22travel.py` red on stock and with the #22 patch alone, green with it, 2 mutants red, on 93cb12f and 7ac453b; the real file through U1 Dry Run with both patches: no drag, no scar (`docs/evidence/issue-22/dryrun-real-print-B-patched-0022b-2.1.0.txt`); offline only, not printed |
| [u1-klipper#18](https://github.com/Snapmaker/u1-klipper/issues/18) | Part cooling fan switches 2-4 s before the toolhead reaches the M106/M107 | patch and red/green/mutant proof for both edges (M106 on and M107 off PWM clocks, plus fan status timed to the PWM and the speed a tool change restores; 6 mutants red); see STATUS.md for CI; upstream draft PR [#25](https://github.com/Snapmaker/u1-klipper/pull/25) |
| [u1-klipper#30](https://github.com/Snapmaker/u1-klipper/issues/30) | With heads of different nozzle sizes, a file whose per-tool nozzle list matches the heads is refused at start (`nozzle diameter mismatch`, code 14): every used head is compared with the list's first entry | patched by `patches/0030-nozzle-diameter-per-tool.patch`: each used file tool is compared with its own entry, on the head it is mapped to; `tests/test_issue30.py` starts the job as Moonraker does (`SDCARD_PRINT_FILE_WITH_PARAMETERS`), red on stock 2.1.0 (3 of 6), green with the patch, 3 mutants red (`docs/evidence/2.1.0/issue-30/`); offline only, not run on a printer with mixed nozzles; upstream draft PR [#31](https://github.com/Snapmaker/u1-klipper/pull/31) |
| [u1-klipper#14](https://github.com/Snapmaker/u1-klipper/issues/14) (side finding) | On a 0.2 mm nozzle PCTG is refused (print start code 25, filament info cleared when the head is set to 0.2): the `PC` prefix test meant for polycarbonate blends also matches `PCTG` | patched by `patches/0014-pctg-allowed-on-02-nozzle.patch` (+3/-1); `tests/test_issue14pc.py` calls the firmware's own `is_allow_to_print`, red on stock 2.1.0 (1 of 5), green with the patch, 2 mutants red (`docs/evidence/2.1.0/issue-14pc/`); function level only, not run on a printer; upstream draft PR [#32](https://github.com/Snapmaker/u1-klipper/pull/32) |
| [u1-klipper#8](https://github.com/Snapmaker/u1-klipper/issues/8) | Runout + resume replaces the head's measured flow calibration with the default | patched; red on 2.0.0 and 2.1.0 (factor 0.023951 becomes 0.020000, live and in `flow_calibrator.json`, when the spool is fed back), green with the patch, 3 mutants red, in a full print with the real runout, reload and Resume path (`tests/test_issue8.py`); upstream draft PR [#27](https://github.com/Snapmaker/u1-klipper/pull/27) |

Credit for finding and describing each bug goes to the people who filed the
issues: alternativniy (#18, who also traced the root cause and pointed to the
mainline fix), SwineFlew931 (#22, who also proposed the fix the patch implements),
abehrman (#22, two prints lost on a stock U1 through the tool-change path, replayed
offline to the exact bad targets) and
mmunchinski (#8, whose 5-second poll of the live and stored factor located the wipe and
whose minimum policy the patch implements).
The six patches are proven on 93cb12f (2.0.0), 7ac453b (2.1.0, 4 November 2026) and ec74215
(2.2.0, 16 December 2026, upstream main on 20 December). On stock 2.1.0 and 2.2.0, #22 still
stops with the same `Move out of range on Y axis: 53.641 445.274 7.000` and #18 still
switches the fan 4366 ms (on) and 4266 ms (off) early; with the patches both pass, and
every mutant fails ([2.1.0](docs/evidence/2.1.0/), [2.2.0](docs/evidence/2.2.0/)). 2.2.0 does
change two of the patched files (`extruder.py`, `filament_parameters.py`), in other places, and
the patches apply unmodified. The test config leaves out the new `[phase_stepping]` sections:
with them the batch-mode process printed the right result and then did not exit. CI runs every
check on the three releases. This project adds the printer-free reproduction, the
patch and the regression test.

Releases: https://github.com/DesignMaster-Solutions/u1-fixpack/releases (zip with the six `.patch` files, `tools/fan_m400.py`, the tests and this documentation; on a `u1-klipper` checkout, `git apply patches/<file>.patch`). Project site: https://designmaster-solutions.github.io/u1-fixpack/.

## #18 on stock firmware, until the patch ships

`tools/fan_m400.py` puts an `M400` before every part-fan `M106`/`M107` (fans with a `P` index,
like the auxiliary and exhaust fans, are left alone; running it twice adds nothing). In Snapmaker
Orca or OrcaSlicer, add `python3 /path/to/fan_m400.py` under Others > Post-processing scripts:
the slicer passes the G-code file and it is edited in place.

Why it works, from the stock code at `93cb12f`: `M106`/`M107` schedule the fan at the MCU's
current time (`klippy/extras/fan.py`, `set_speed_from_command`, line 85), not at the move the
slicer put them in front of, which is the bug. `M400` (`toolhead.wait_moves`) holds the next
command until the queued moves are done, so "now" is then the end of that move.

Measured on the stock firmware, 2.0.0, 2.1.0 and 2.2.0, no patch (`tests/run_fan_m400.py`, in CI):

| #18 fixture | fan on | fan off |
|---|---|---|
| as sliced | 4566 ms early | 4466 ms early |
| after `fan_m400.py` | 240 ms early | 240 ms early |

The 240 ms is the firmware's restart buffer before the next move after a full stop. One caveat on
the method: in Klipper's batch mode `M400` does not wait (`klippy/toolhead.py` line 556,
`if not self.can_pause: break`), so both runs enable `DRYRUN_WAIT_MODEL` in
`tests/firmware/dryrun_tracer.py`, which lets the MCU clock catch up with the drained queue after
each wait, the exit condition of that loop on the printer. Without the model the harness shows the
same 4366 ms either way. Not tried on a physical U1 yet: if you do, please say in the forum topic
or an issue whether the fan now switches where the slicer put it, either way.

Cost: the toolhead stops for a moment at every part-fan change: 73, 45 and 37 stops in the three
example prints of [u1-dryrun](https://github.com/DesignMaster-Solutions/u1-dryrun/tree/main/examples).
On a print with many overhang fan changes that can leave small marks where it stops. The patch
has no such cost.

## Time left until the next pause (forum 44522)

`tools/pause_eta.py` adds `M117 Next pause in N min` to the sliced file, from numbers Snapmaker Orca
already writes: each `M73 P<pct> R<min>` carries the remaining print time, so the time to the next
`M600`/`PAUSE`/`M601` is the remaining time now minus the remaining time at that pause. The message
is written only when the number changes, and `M117 Last pause done` follows the last pause. Add
`python3 /path/to/pause_eta.py` under Others > Post-processing scripts (works next to `fan_m400.py`;
running it twice adds nothing).

Where you see it: `M117` sets `display_status.message` (the U1 `printer.cfg` includes `fluidd.cfg`,
which enables `[display_status]`), so Fluidd, Mainsail or any Moonraker client shows it. The U1
touchscreen app is closed source and does not show `M117` today (forum 44602). The minutes are the
slicer estimate at 1% steps, not a live measurement. `tests/run_pause_eta.py` checks a synthetic file
and a real 2.4.1 U1 file (39 min, a pause added at 20 min left: 21 messages, 19 min down to 0).
Not yet run on a printer.

## Start line refused on some toolheads (forum 44046)

In [topic 44046](https://forum.snapmaker.com/t/44046) prints stop right at the start with
`Move out of range on Y axis: 84.9 -0.09 2.0` (error 0003-0522-0001-0013) on toolheads 1, 3
and 4, never on 2. There is no firmware bug to patch here, only a 1 mm margin. The firmware sets
each head's offset to its calibrated base position minus the midpoint of the four heads' range
(`get_center_base_position` in `klippy/kinematics/extruder.py`), so the lowest head always sits
at minus half the Y spread, and the stock machine start G-code draws its purge line at
`G0 X85 Y1`. With a Y spread over 2 mm, a head more than 1 mm below the midpoint is sent under
`position_min: 0` whenever it is the print's first tool, which is why recalibrating did not
help: it measures the same spread again.

`tests/run_start_line.py` gives T0 the offset (-0.10, -1.09) on the real firmware and gets the
reporter's exact error, `84.900 -0.090 2.000`; the same head passes with the line at Y5
(toolhead Y 3.91), and the high head (+1.09) passes at Y1, on 2.0.0 and 2.1.0
([evidence](docs/evidence/start-line-44046/)). To check your own heads, ask Moonraker for
`/printer/objects/query?extruder=extruder_offset&extruder1=extruder_offset&extruder2=extruder_offset&extruder3=extruder_offset`:
a Y below -1.0 means the stock line fails when that head starts the print. Moving the line to
Y5 in the machine start G-code, as the reporter did, covers offsets down to -5 mm.

Confirmed on the reporter's physical U1 (firmware 2.1.0, [post 5](https://forum.snapmaker.com/t/44046/5),
5 November 2026): Moonraker gave Y offsets of -1.129, +1.129, -1.055 and -1.010 for heads 1 to 4. The three
below -1.0 are the ones that failed, and head 2 never did. The profile change is proposed upstream in
[Snapmaker/snapmaker-profiles#5](https://github.com/Snapmaker/snapmaker-profiles/pull/5) (the line at Y5 in
the four U1 nozzle profiles, for [Snapmaker/OrcaSlicer#1143](https://github.com/Snapmaker/OrcaSlicer/issues/1143)).

## A saved preset that only works in one project (OrcaSlicer#1207)

From 2.5.0-alpha on, the slicer saves such a preset as self-contained (read in the code, not tried in the window).
The tool below is for presets already saved by older versions.

Snapmaker Orca 2.4.1 saves a user preset as the keys that differ from its parent plus
`"inherits": "<parent>"`. When the parent is a "Project-inside preset", it only exists inside that
`.3mf`, so the saved file is skipped in every other project (`import_json_presets`: "can not find
inherit preset for user preset"). `tools/flatten_preset.py` reads the parent chain from the `.3mf`
and writes one preset with every key and no parent:

```
python3 tools/flatten_preset.py project.3mf                       # lists the presets inside
python3 tools/flatten_preset.py project.3mf saved_preset.json     # the partial file from AppData
python3 tools/flatten_preset.py --system <slicer>/system/Snapmaker/process saved_preset.json   # parent is a system preset: full copy that survives a rename
```

Then File > Import > Import Configs. `compatible_printers` is set to the project's printer, because
a converted parent often still lists the printers it came from and would be hidden on the U1
(`--printer` changes it). Checked on the project attached to the issue: 7 keys in, 335 out, and the
2.4.1 command line slices with it (0.24 mm, 10% infill, 1 wall from the parent; no brim, no tower
from the child). Not checked: the import dialog itself, and Windows. For the command line the file
also needs `"type": "process"`, and that project's `wipe_tower_filament = 0` had to be removed
(the 2.4.1 CLI exits 139 with it; the desktop app opens the same project fine).

A project written by a converter (U1convert) or an older slicer has no `process_settings_N.config`,
only the merged `project_settings.config`. The slicer builds the Project-inside preset from it and
names it `<print_settings_id>(<file name>)`; the tool does the same, taking the process keys
(`Preset::print_options()` of 2.4.1), and accepts the project under a new file name. Checked on the
second project from the issue: 316 keys out. A key the project does not carry takes the slicer
default on import. A preset whose parent is a system preset needs none of this: that parent ships
with the slicer.

## Black G-code thumbnail color regression (Orca PR #1325)

[Snapmaker Orca PR #1325](https://github.com/Snapmaker/OrcaSlicer/pull/1325) addresses
[an owner's unreadable black preview](https://forum.snapmaker.com/t/44554).
The previous test checked the export flag but did not execute the color adjustment.
The new proof compiles the original C++ helper, color class, and floor selector from
pinned sources, avoiding the GUI/nanosvg linker conflict. Fifty checks cover black,
dark grey, alpha boundaries, bright channels, the legacy scene path, and all four
G-code/no-light combinations. Stock fails; the PR passes.

[Reproduction, mutation results, source hashes and limits](docs/evidence/orca-thumbnail-20261203/README.md).
This checks color values before rendering, not OpenGL pixels, painted/LOD rendering,
or readability on a physical U1 screen.

## Phase3 feeder ramp regression (PR #39)

The phase3 retry motor ramp now has an executable regression on the actual firmware block:
six tests pass on [PR #39](https://github.com/Snapmaker/u1-klipper/pull/39), and the stock revision
fails with duty 1.0 where the first retry should request 0.85. Both encoder channels, soft/hard
filament, exhaustion and motor-error cleanup are covered. All 18 mutants in the scoped ramp
campaign are detected. [Reproduction, source hashes and limits](docs/evidence/phase3-duty-20261202/README.md).
This is an isolated software test with simulated peripherals, not physical U1 validation.

## Fixes offered in u1-moonraker

The U1 also ships Snapmaker's fork of Moonraker. Three defects there are offered as pull requests
on `Snapmaker/u1-moonraker`, each with the test in the PR. None was run on a printer.

| Pull request | What U1 owners see | Proof |
|---|---|---|
| [u1-moonraker#11](https://github.com/Snapmaker/u1-moonraker/pull/11) (fixes [#4](https://github.com/Snapmaker/u1-moonraker/issues/4)) | The shipped `moonraker.conf` trusts `192.0.0.0/8`, sixteen million addresses that are mostly public, where the private range `192.168.0.0/16` was meant | one-line config change |
| [u1-moonraker#12](https://github.com/Snapmaker/u1-moonraker/pull/12) (fixes [#2](https://github.com/Snapmaker/u1-moonraker/issues/2)) | A filament type with a space, such as `"PLA Matte";PLA`, is stored as `PLA Matte";PLA`: quotes were stripped from the ends of the whole value, not from each entry | the firmware's own `metadata.py` on the issue's value, before and after; 7 test cases, 3 red on main, 7 green |
| [u1-moonraker#13](https://github.com/Snapmaker/u1-moonraker/pull/13) | Since firmware 1.6.0 a file sliced by Cura, or by any slicer outside the Orca family, gets no metadata at all: five keys added to `SUPPORTED_DATA` only have a parser in the PrusaSlicer class, so the script dies with `AttributeError` | a Cura file on main exits 255 with no JSON, on the branch exits 0 with metadata; 37 test cases, 7 red on main, 37 green |

## Read from the source, no patch

Two open firmware issues had no answer and can be settled by reading the code, and on 27 Dec 2026 a U1 owner
reported a third case in the slicer's print dialog. No patch is offered for
them; each note says what the code does, where, and what is still unknown.

| Issue | What the source says |
|---|---|
| [u1-klipper#14](https://github.com/Snapmaker/u1-klipper/issues/14) | PCTG calibrates flow at 220 C because PCTG is in none of the filament tables and the print file's temperature is dropped when any other file parameter fails one combined check. [Note](docs/upstream/issue-14-pctg-flow-temp-20261112.md). Waiting for the reporter's klippy.log before writing a patch. |
| [u1-klipper#15](https://github.com/Snapmaker/u1-klipper/issues/15) | The PSU fan table's columns 3 and 4 are numbers of heads, not speeds. Stock asks for 60 % while a head is set above 45 and 100 % only with three heads on and one above 260; both tables proposed in the issue never reach their second row. [Note](docs/upstream/issue-15-power-fan-table-20261112.md), pinned by `tests/test_power_fan_table.py` on the firmware's own `heater_fan.py` (1.6.0, 2.0.0, 2.1.0). |
| [OrcaSlicer#1323, comment of 27 Dec](https://github.com/Snapmaker/OrcaSlicer/pull/1323#issuecomment-8132298469) | A spool typed `PLA+` in Spoolman disables Start Print ("Detected filament type mismatches") whatever preset is selected. The dialog's type check lower-cases both names and drops `-`, `_` and spaces but keeps `+`, so `PLA+` on the machine never equals `PLA` in the file. Same function in 2.4.0 to 2.4.3, current main and the #1323 build; 2.3.6 has no such check. The dialog is a compiled bundle with no source in the repo, so this is for the Snapmaker team. [Note](docs/upstream/orca-pla-plus-print-dialog-20261227.md), with the reporter's workaround and what it costs. Not run on a printer by me. |

## On the Extended firmware

The community [Extended firmware](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware)
builds stock 2.1.0 plus its own Klipper patches (`overlays/firmware-extended/11-patch-klipper`,
01 to 08) and still has both bugs. Measured on its `develop` at 601e196 (4 November 2026):

| Tree | #18 fan on | #18 fan off | #22 (3 cases) |
|---|---|---|---|
| Extended as built (2.1.0 + 01..08) | 4366 ms early | 4266 ms early | 3/3 fail, `Move out of range on Y axis: 35.000 450.500 1.200` |
| Extended + both patches as 09 and 10 | 10 ms after the step | 10 ms after the step | 3/3 pass |

The 10 patches apply in order with the command the Extended build uses
(`patch -F 0 --no-backup-if-mismatch -p1`), and that tree is byte-identical to the one tested
([evidence](docs/evidence/extended-2.1.0/)). Checked on the u1-klipper 2.1.0 source, not on the
firmware image's rootfs. Reproduce: `tests/extended/fetch.sh`, then `apply.sh` and
`format.sh` in the image (commands in each file), then `python3 tests/extended/prove_extended.py`.
For #18 on the Extended firmware, use
[pull request #787](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/787)
by @alternativniy: the same motion-queue approach, opened there on 15 October and tested on a U1.
The #22 patch is offered there as 10 in the Klipper overlay, in
[pull request #869](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/869),
so a U1 owner can flash a test build from it; it touches only `exclude_object.py` and, applied
without the fan patch, `test_issue22` still goes from 3/3 fail to 3/3 pass (5 November).

## How it works

The firmware runner comes from [U1 Dry Run](https://github.com/DesignMaster-Solutions/u1-dryrun)
(same author): it builds u1-klipper at the pinned commit, generates the data
dictionaries for the U1's boards from the Kconfig files in `lava/`, and runs
Klipper in batch mode. A bug counts as reproduced only when the firmware's own
output shows it (an error it raises, a position it reports, the time a command is
scheduled at), never when a mock says so.

The #18 regression decodes the e0 MCU output with Klipper's `parsedump.py` and
the U1 `at32f415_config.dict`. It compares the fan PWM clock with the first
extruder step clock in the move after `M106`; the 12 ms tolerance is two 5 ms
PWM cycles plus 2 ms for step and scheduling quantization. A second fixture
(`issue18-m107.gcode`) does the same for the off edge: fan on and settled, then
`M107` queued behind travel moves. On 2.0.0 the fan stops 4266 ms before the
next extrusion; with the patch, 10 ms after it. A mutant that leaves `M107`
immediate (`tests/mutants/18-m107-immediate.patch`) must fail.
It also checks the fan status the firmware reports: with the patch, status still
shows the old speed while the move is queued, and the new one after `M400`. Two
mutants that keep the PWM on time but get the status wrong (never updated, updated
at parse time) must fail those checks.

The status changes when the PWM does, not when it is scheduled. alternativniy found this
reviewing upstream PR #25: the lookahead callback runs when the move is planned, so a status
set there shows the new speed before the fan changes, by up to the queued move time, and his
users saw the screen and Fluidd run ahead on hardware. The fix is his idea from Extended PR
#787, written for this patch: `set_speed()` records `(print_time, value)` once the final print
time is known (after `FAN_MIN_TIME` spacing and kick-start), and `get_status()` reports a value
only when `estimated_print_time()` reaches it, dropping the pairs it consumed.
`tests/run_fan_status.py` (in CI) proves it on the real firmware: `M106 S255` queued behind a
5 s extrusion, the lookahead flushed so the PWM is scheduled at print time 1.025931 s (e0 PWM
clock 147,734,025 at 144 MHz), and the status read with the batch-mode MCU clock modeled by
`DRYRUN_WAIT_MODEL` (the file-output MCU otherwise reports 0): 0.0 at 0.350 s and 1 ms before
the PWM, 1.0 at the PWM and after `M400`, on 2.0.0 and 2.1.0. The previous version of this
patch (`tests/mutants/18-status-at-schedule.patch`) shows 1.0 from 0.350 s and fails
([evidence](docs/evidence/fan-status/), [2.1.0](docs/evidence/2.1.0/fan-status/)).

A tool change right after `M106` restores the last requested speed on the new head
(`tests/run_toolchange_fan.py`, in CI). alternativniy asked this on Extended PR #787: could `T1`
right after two quick `M106` save a stale value? Since the status now lags the request, the U1
tool change (`_cmd_SWITCH_EXTRUDER` in `klippy/kinematics/extruder.py`) restores
`get_requested_speed()` instead of reading the status, as #787 does. Measured from the PWM the
new head's e1 MCU receives, on 2.0.0 and 2.1.0, with the MCU clock modeled: `M106 S255` then
`T1`, and `M106 S64` settled then `M106 S128` + `M106 S255` then `T1`, restore 1.0 on stock and
patched firmware. A mutant that restores the status (`tests/mutants/18-toolchange-reads-status.patch`)
restores 0.502 (S128) in the second case: after `wait_moves()` the S255 PWM, 100 ms
(`FAN_MIN_TIME`) after S128, is still ahead of the MCU clock. A mutant that reads the status
before `wait_moves()` (`tests/mutants/18-toolchange-status-before-flush.patch`) restores 0.0 in
both. Both fail ([evidence](docs/evidence/toolchange-fan/summary.txt),
[2.1.0](docs/evidence/2.1.0/toolchange-fan/summary.txt)).

`tests/firmware/prep_cfg.py` and `tests/firmware/dryrun_tracer.py` are derived
from U1 Dry Run under the same GPL-3.0 license. The issue #22 fixture exercises
the stock `EXCLUDE_OBJECT`, pause park, and E-only resume paths. Because batch
mode has no print lifecycle, `DRYRUN_PRINT_START` calls Klipper's real
`print_stats.note_start()`; hardware-only sensor sections are omitted by the
config preparer. The emitted position and range error still come from the real
firmware code.

## Limits

- Batch mode has no physics and no real sensors. Anything that depends on them is
  simulated at the firmware's own boundary and says so in the test.
- A fix proven here is a fix of the firmware logic. Each patch still needs a run on
  a physical U1, and that is asked for openly in each pull request.
- Built with AI coding assistance.

## License

GPL-3.0, the same license as u1-klipper.
