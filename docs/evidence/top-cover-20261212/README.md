# Ten minutes of exhaust after an ASA print: an owner's question made reproducible

> **Update, 12 Dec (US time): the owner tried it and the exhaust did not stop.**
> The owner's [console](https://forum.snapmaker.com/t/44688/7) shows the end line working
> (COOL CHAMBER with DELAY_OFF=600, then IDLE with EXHAUST_FAN_DELAY_OFF=600), yet
> the fan kept running. The end line alone is **not sufficient**. With "Activate air
> filtration" ticked in the filament preset, the slicer writes `M106 P3 S178` (70%)
> after the machine end G-code, so after `PRINT_END`. A new exhaust speed cancels the
> pending off-timer. The replay below now includes that command and reproduces the
> owner's two photos: 70% / 60% at the end, 70% / 0% after 15 minutes.
> [My correction](https://forum.snapmaker.com/t/44688/8) is to untick that option;
> setting it to 0% would stop the fan at once. Another owner reported the same
> `M106 P3 S178` in [43904](https://forum.snapmaker.com/t/43904).
> Open point: the published `printer.cfg` has had no P3 fan since 1.3.0, so the
> route from `M106 P3` to the cover on that machine is inferred, not shown in source.
> **13 Dec: confirmed by the owner.** After printing with the re-sliced file he wrote
> [“That worked, thanks for your help.”](https://forum.snapmaker.com/t/44688/11)
> This is his report from his U1; I did not see the fan or the timing myself.
>
> **Later the same day: the owner's re-sliced file has the right ending.** They unticked
> the option and shared the G-code in [44688/9](https://forum.snapmaker.com/t/44688/9)
> (Snapmaker Orca 2.4.2, ABS, 13m54s). It has no `M106 P3`, and the end line sits
> before `PRINT_END`. Replaying that file's own commands gives 10 minutes of exhaust,
> then off ([owner-file-replay.log](owner-file-replay.log)). With `M106 P3 S178` put
> back after `PRINT_END`, the replay reports that the exhaust never stops. I asked for
> a test print ([44688/10](https://forum.snapmaker.com/t/44688/10)) and gave the other
> owner the same setting ([43904/2](https://forum.snapmaker.com/t/43904/2)).

rcthomps wants the U1 top cover to exhaust for ten minutes after ASA/PA prints,
without changing the end behavior of his PLA/PETG profiles. He supplied photos and
asked for that behavior in [forum 44688/3](https://forum.snapmaker.com/t/44688/3),
then asked about regular OrcaSlicer with a send plugin in
[44688/5](https://forum.snapmaker.com/t/44688/5).

This report belongs to [U1 Fix Pack's Cash Fund entry](https://forum.snapmaker.com/t/44036).
The [Phase 2 rules](https://forum.snapmaker.com/t/43732) include reusable tools,
real user pain points and community discussion under **U1 Ecosystem Contribution**.
The submission links to this repository. Previously the answer and its test lived
outside that linked material; this package makes both inspectable and repeatable.
It does not establish a higher jury score, a prize or payment for a pull request.

## What is observed, and what is simulated

The real input is the owner's question and follow-up, not an instrumented print.
My [first answer](https://forum.snapmaker.com/t/44688/4) proposes an end-G-code line;
my [compatibility answer](https://forum.snapmaker.com/t/44688/6) distinguishes the
two slicers. The owner called the plugin "Snap Send"; I explicitly assumed
[LayerLab Set & Send](https://layerlab.store/pages/set-and-send), not a confirmed
plugin identity or version on his machine. The owner later ran the end line on
the printer; see the update above for the result.

The firmware replay runs `Purifier` methods from the unmodified
[`purifier.py` at 7ac453b](https://github.com/Snapmaker/u1-klipper/blob/7ac453b50fe6779b2ec0b759038a17da5e6d671d/klippy/extras/purifier.py).
Fans, reactor time, configuration storage and a constant 50 C chamber are simulated.
The relative tachometer import is replaced with `None`; it is not exercised.
Mode setup methods are called directly. With a sliced file as second argument, the
replay reads that file's `SET_PURIFIER_MODE` and post-`PRINT_END` `M106 P3` lines;
it does not slice, and it ignores every other command.

| Seconds after simulated PRINT_END idle transition | Stock ASA exhaust / inner | With end line exhaust / inner |
|---|---|---|
| 1 | 0 / 0.6 | 1.0 / 0 |
| 300 | 0 / 0.6 | 1.0 / 0 |
| 599 | 0 / 0.6 | 1.0 / 0 |
| 601 | 0 / 0 | 0 / 0 |

These are normalized fan commands, **not measured airflow**. No cooling alarm was
reported in the simulated workaround run. The separate PLA case starts from a
fresh object; it is not evidence of settings surviving an ASA-to-PLA transition
on the same printer. See [firmware-replay.log](firmware-replay.log).

With `M106 P3` applied after the idle transition (called directly as
`set_exhaust_fan_speed`, see the open point above):

| Seconds | Stock end + S178 | End line + S178 | End line + S0 |
|---|---|---|---|
| 1 | 0.7 / 0.6 | 0.7 / 0 | 0 / 0 |
| 900 | 0.7 / 0 | 0.7 / 0 | 0 / 0 |
| 3600 | 0.7 / 0 | 0.7 / 0 | 0 / 0 |

## Workaround and compatibility

The end command tested is:

```gcode
SET_PURIFIER_MODE MODE=1 DESIRE_TEMP=0 FAN_SPEED=1.0 DELAY_OFF=600
```

It switches from keep-warm to exhaust before `PRINT_END`; the idle transition then
uses the saved exhaust delay. It stops the inner fan and requests full exhaust
power, unlike the stock 0.6 inner-fan command. This is a user-preset workaround,
not a change to upstream firmware.

The complete slicer-specific instructions remain in the two linked forum answers:
Snapmaker Orca uses `chamber_cooling_mode==0`; regular Orca's U1 start profile uses
`min_vitrification_temperature > 70`. Do not paste the Snapmaker-only variable
into regular Orca. Those conditions were read in source, not validated by slicing
in this replay, and custom filament presets can change their values.

For compatibility I run LayerLab's original `cover_plan` and `apply_cover` on a
synthetic ASA G-code list containing both the MODE=3 start command and the end
command above. The choices are represented by the plan fields its pop-up uses;
the UI itself is not opened. Only logging is silenced.

| Top Cover choice | Plugin 1.0.12 | Script 1.0.7 |
|---|---|---|
| Auto | Both commands preserved; label is `custom setting` | Same |
| keep-warm chosen manually | End command removed; one start command remains | Same |
| weak chosen manually | End command removed; one start command remains | Same |
| Top Cover off | All purifier commands removed | Same |

All eight cases passed, including exact output-list assertions for Auto and
command-count assertions for manual/off choices. See [cover-replay.log](cover-replay.log).
This identifies a compatibility limitation; it does not patch LayerLab's tool.

## Reproduce without a printer

Use Python 3 standard library only. Download the sources to a temporary directory;
do not run the downloaded plugin as a command-line application:

```sh
curl -fL https://raw.githubusercontent.com/Snapmaker/u1-klipper/7ac453b50fe6779b2ec0b759038a17da5e6d671d/klippy/extras/purifier.py -o /tmp/purifier.py
curl -fL https://license.layerlab.store/assets/set-and-send-plugin-v1.0.12.zip -o /tmp/cover-plugin.zip
curl -fL https://license.layerlab.store/assets/set-and-send-v1.0.7.zip -o /tmp/cover-script.zip
unzip -p /tmp/cover-plugin.zip 'Set and Send plugin 1.0.12/set_and_send.py' > /tmp/cover-plugin.py
unzip -p /tmp/cover-script.zip 'Set and Send/set_and_send.py' > /tmp/cover-script.py
cd docs/evidence/top-cover-20261212
shasum -a 256 /tmp/purifier.py /tmp/cover-plugin.py /tmp/cover-script.py
python3 firmware_replay.py /tmp/purifier.py
python3 firmware_replay.py /tmp/purifier.py your-sliced-file.gcode  # exit 1 if the exhaust never stops
python3 cover_replay.py /tmp/cover-plugin.py /tmp/cover-script.py
```

Expected source SHA-256 values, in that order:

```text
2a23fddf13672da25b8c80333f7b3176fa898643bf841d2d9c4503199c1bd7cc
1710152790011c77e2da40cf83b2ce6d5bc98a116548c58b6f70c1da7abb395d
bf62b96d00483c3dbe0937352422674f36d1ccf85839c2311d13f523e7830699
```

`cover_replay.py` refuses a changed source hash. The original firmware and LayerLab
source are not redistributed here. Credit for the report belongs to rcthomps,
the firmware to Snapmaker, and the plugin to LayerLab. My contribution is the
diagnosis, workaround, compatibility replay and this reproducible report.

## Limits and next evidence

No printer connection, upload, physical print, sensor reading, airflow or emissions
measurement was performed. No upstream change or release is
claimed. The one physical result is the owner's own report in
[44688/11](https://forum.snapmaker.com/t/44688/11) that the corrected workaround worked;
it covers this slicer setting on his U1, not the firmware patches in this repo, and
gives no timing or airflow figure. Still open: whether `M106 P3 S178` sent from the
console moves the exhaust on that firmware version.
