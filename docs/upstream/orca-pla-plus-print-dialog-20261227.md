# A `PLA+` spool blocks Start Print in Snapmaker Orca's print dialog (27 Dec 2026)

Reported by a U1 owner on 27 Dec 2026 while testing the build of OrcaSlicer#1323
([comment](https://github.com/Snapmaker/OrcaSlicer/pull/1323#issuecomment-8132298469)): with the spool in toolhead 1
typed `PLA+` in Spoolman (PAXX 2.1.2-paxx12-25, Spoolman 0.27.1, SpoolLink), Print Preprocessing says "Detected filament
type mismatches between the machine and the print file (1)" and Start Print is disabled, with `Generic PLA` and with his own
`SUNLU PLA+` preset alike. Changing only the Spoolman material to `PLA` clears it. His table has four rows and is in the comment.

## What the source says

The dialog is the web UI bundled in `resources/web/flutter_web/main.<hash>.js`. It is compiled Flutter; the Dart source is
not in the repository. The message key is `nozzle.mismatch.material`, returned when this function is false
(2.4.3, `main.b347974c91352c2f.js`, lines 37229 to 37242; `a` is the file's type, `b.b` and `b.c` are two fields of the
machine slot, read here as type and sub type):

```js
a95(a,b){var s,r,q=A.iD(a)
if(q.length===0)return!1
s=A.iD(b.b)
if(s.length===0)return!1
if(q===s)return!0
r=A.iD(b.c)
if(r.length===0||r===s)return!1
return q===s+r},
iD(a){ ... a.toLowerCase() ... if(p===45||p===95||p===32)continue ... }
```

`iD` lower-cases the name and drops `-` (45), `_` (95) and space (32). `+` is 43 and stays. So a slot reported as `PLA+`
is `pla+`, a file sliced with a preset whose Type is `PLA` is `pla`, and neither `q===s` nor `q===s+r` can hold.

## Which versions

Same function in the bundles of v2.4.0, v2.4.1, v2.4.2, v2.4.3, `main` at 4f3c591d2 (2.5.0) and the PR head 1f20121.
v2.3.6 has no `mismatch.material` key. It came with the 2.4.0 dialog and is not a regression of any later build.

To check a version:

```sh
f=$(git ls-tree -r --name-only v2.4.3 resources/web/flutter_web | grep 'flutter_web/main\..*js$')
git show v2.4.3:$f | grep -n -B12 'if(p===45||p===95||p===32)continue'
```

## Not checked

- Which component puts `PLA+` in the slot's type. PAXX and SpoolLink were not read.
- What stock firmware reports for a tagged PLA+ spool.
- The Type field of the reporter's `SUNLU PLA+` preset (asked in the
  [reply](https://github.com/Snapmaker/OrcaSlicer/pull/1323#issuecomment-8132488777)).
- Nothing here was run on a printer by me.

## Workaround and its cost

Set the Spoolman material to `PLA` (the reporter's own finding). From the code of #1323, not tested: filament sync looks
for a preset named vendor + material, so with `PLA` it looks for `Sunlu PLA` and no longer finds a preset named
`SUNLU PLA+`; a copy of the preset named `SUNLU PLA` should restore the automatic pick.

No patch is offered: the dialog's source is not public.
