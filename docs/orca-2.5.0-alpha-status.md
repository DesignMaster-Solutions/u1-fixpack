# Snapmaker Orca 2.5.0-alpha: what it fixes and what is still there

Snapmaker published [v2.5.0-alpha](https://github.com/Snapmaker/OrcaSlicer/releases/tag/v2.5.0-alpha) on
17 Dec 2026 (02:46 UTC). I ran the same files on the official 2.4.2 and 2.5.0-alpha downloads, from the
command line. No printer and no desktop window were used.

## Run on both official builds

| What the owner sees | 2.4.2 | 2.5.0-alpha | Fix offered |
|---|---|---|---|
| Windows: command-line 3MF export crashes ([#1019](https://github.com/Snapmaker/OrcaSlicer/issues/1019)) | crash, 0xC0000005, no file | **fixed**: exit 0, 3MF with its 5 thumbnails ([one of them](evidence/orca-2.5.0-alpha/windows-plate_1.png)) | [#1226](https://github.com/Snapmaker/OrcaSlicer/pull/1226), see credit below |
| Windows: output path too long ([#1120](https://github.com/Snapmaker/OrcaSlicer/issues/1120)) | exit -100, no G-code, the path is not named | still there, same result | [#1233](https://github.com/Snapmaker/OrcaSlicer/pull/1233), open |
| OpenSCAD 3MF: every part lands on filament 1 ([forum 44604](https://forum.snapmaker.com/t/44604)) | 3 parts, all on filament 1 | still there | [#1322](https://github.com/Snapmaker/OrcaSlicer/pull/1322), merged only into Snapmaker's internal test branch |
| OpenSCAD 3MF: 20 colors inside one part | filament 1, no painted triangle | still there | [#1330](https://github.com/Snapmaker/OrcaSlicer/pull/1330), same branch |
| "No sparse layers" leaves out the first prime tower layer ([forum 44515](https://forum.snapmaker.com/t/44515)) | tower starts at layer 190 of the test project | still there, same layer | [#1324](https://github.com/Snapmaker/OrcaSlicer/pull/1324), open |
| 3MF without project settings crashes the command line | crash on macOS (signal 11) | still there | [#1142](https://github.com/Snapmaker/OrcaSlicer/pull/1142) by kbaker827, open (mine was a duplicate, closed) |

Credit for #1019: the fix in this release was written by kenshin627
([#1178](https://github.com/Snapmaker/OrcaSlicer/pull/1178)). My #1226 is the backport of it to `main`, plus the Windows before/after runs.

## Credited in the release notes

Bug fix 36 of the release notes: "Fixed a build failure on the GitHub macOS build environment caused by a zstd linking issue.
(Thanks to GitHub community user @alandebortolo; PR #1237)". It repairs Snapmaker's macOS builds; it changes nothing on the printer.

## Fixed by Snapmaker another way, so I closed mine

- [#1235](https://github.com/Snapmaker/OrcaSlicer/pull/1235), a saved preset that only works in one project (#1207): the release saves it
  as a self-contained preset (commit 76b19255d3). Read in the code, not tried in the window.
- [#1286](https://github.com/Snapmaker/OrcaSlicer/pull/1286), warning for a part too close to the tower with "No sparse layers" (#1211): the release
  refuses the risky layouts ([runs](https://github.com/DesignMaster-Solutions/u1-dryrun/blob/main/docs/orca-2.5.0-alpha-status.md)).
- [#1308](https://github.com/Snapmaker/OrcaSlicer/pull/1308), closed earlier for the same reason.

## Run it yourself

[`check_cli.py`](evidence/orca-2.5.0-alpha/check_cli.py) runs the four cases that are not Windows-only (both OpenSCAD files, the prime tower,
the 3MF without settings) on the Orca you have installed. It needs Python 3 and nothing else:

```
python3 docs/evidence/orca-2.5.0-alpha/check_cli.py "/Applications/Snapmaker Orca.app/Contents/MacOS/Snapmaker_Orca"
```

[Its output on both versions](evidence/orca-2.5.0-alpha/macos.txt) (macOS, Apple Silicon). Windows portable zip of 2.5.0-alpha used above, SHA-256
`2064332C042DB829A4B10F5927BEE22E48277E0400F8EF9B77F59FD86B15ABA9`.

## Limits

- 2.5.0-alpha is a test release. Nothing here was printed.
- The other open pull requests were not run against it. "Still there" is claimed only for the rows above.
