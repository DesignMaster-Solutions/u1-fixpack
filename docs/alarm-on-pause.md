# A phone alarm when the U1 pauses or stops (no patch)

Asked on the forum: [Fault Alarm - How?](https://forum.snapmaker.com/t/44319). The U1 has no sounder,
but the Moonraker it ships can already push a notification when the job changes state.

## What the firmware does (read in the source, 2.1.0)

- `klippy/extras/filament_entangle_detect.py`: on a tangle it sends the pause command and runs `PAUSE`.
  So a tangle ends as a **paused** job, the same state a runout leaves.
- `moonraker/components/job_state.py` turns that into the event `job_state:paused`, and
  `moonraker/components/notifier.py` forwards the events `started, complete, error, cancelled, paused,
  resumed` to any service [Apprise](https://github.com/caronc/apprise/wiki) knows.
- `pyproject.toml` of Snapmaker/u1-moonraker pins `apprise==1.8.0`, so the dependency is part of the
  firmware's own requirement list. The shipped `lava/moonraker.conf` has no `[notifier]` section.

## The recipe

Add to `moonraker.conf` and restart Moonraker:

```ini
[notifier night_alarm]
url: ntfy://u1-alarm-PICK-A-LONG-RANDOM-NAME?priority=max
events: paused, error, cancelled
title: Snapmaker U1
body: U1 {event_name}: {event_args[1].filename}
```

Install the free [ntfy](https://ntfy.sh) app on the phone, subscribe to the same topic name and let
it override Do Not Disturb for max priority: that is the audible alarm. The topic name is the only
secret on the public ntfy.sh server, so make it long. For a printer with no internet, point the URL at
a ntfy server on the LAN (`ntfy://192.168.x.y/topic`) or use any other Apprise URL (Telegram, Pushover,
e-mail, a Home Assistant webhook that rings a speaker).

Check it without waiting for a tangle: `curl http://<printer>:7125/server/notifiers/list` must show
`night_alarm`, then pause a print by hand and the phone should ring. (The component also has a test
call, `/debug/notifiers/test`, but it only exists when Moonraker runs in debug mode.)

## Without the false alarm on an automatic refill

Pointed out by ReplixCast in the same topic: a runout is also a pause, and the U1 can carry on by
itself. Read in `klippy/extras/filament_switch_sensor.py` and `print_task_config.py` (2.1.0): on a
runout the sensor runs `PAUSE IS_RUNOUT=1`, then `INNER_AUTO_REPLENISH_FILAMENT`. If another head holds
a matching spool (`auto_replenish_filament` defaults to on) it issues `RESUME REPLENISH=1` in the same
handler and the print goes on; only when no head matches does it raise the runout exception and stay
paused. A tangle never takes the refill path. So `events: paused` rings for a refill that needed
nobody.

Moonraker cannot tell the two apart at the moment of the pause, but time can: ring only when the same
pause has lasted longer than a refill does. Take `paused` out of the notifier and let Klipper call it:

```ini
# moonraker.conf
[notifier night_alarm]
url: ntfy://u1-alarm-PICK-A-LONG-RANDOM-NAME?priority=max
events: error, cancelled
title: Snapmaker U1
body: U1 {event_name} {event_message}{event_args[1].filename if event_args else ""}
```

{% raw %}
```ini
# Klipper config
[gcode_macro NIGHT_ALARM]
# seconds one pause must last before the phone rings; the worst refill measured on a U1 was 113 s
variable_wait: 150
# print_duration of the pause being watched (-1 = none), when it was first seen, and if it rang
variable_pause_id: -1.0
variable_since: 0.0
variable_rang: 0
gcode:

[delayed_gcode night_alarm_watch]
initial_duration: 5
gcode:
  {% set v = printer["gcode_macro NIGHT_ALARM"] %}
  {% set ps = printer.print_stats %}
  {% if ps.state == "paused" %}
    {% if (ps.print_duration - v.pause_id)|abs > 1 %}
      SET_GCODE_VARIABLE MACRO=NIGHT_ALARM VARIABLE=pause_id VALUE={ps.print_duration}
      SET_GCODE_VARIABLE MACRO=NIGHT_ALARM VARIABLE=since VALUE={ps.total_duration}
      SET_GCODE_VARIABLE MACRO=NIGHT_ALARM VARIABLE=rang VALUE=0
    {% elif v.rang == 0 and ps.total_duration - v.since >= v.wait %}
      {action_call_remote_method("notify", name="night_alarm", message="paused " ~ (ps.total_duration - v.since)|int ~ " s: " ~ ps.filename)}
      SET_GCODE_VARIABLE MACRO=NIGHT_ALARM VARIABLE=rang VALUE=1
    {% endif %}
  {% elif v.pause_id != -1 %}
    SET_GCODE_VARIABLE MACRO=NIGHT_ALARM VARIABLE=pause_id VALUE=-1.0
  {% endif %}
  UPDATE_DELAYED_GCODE ID=night_alarm_watch DURATION=5
```
{% endraw %}

How it tells one pause from the next: in `klippy/extras/print_stats.py` (2.1.0) `print_duration` stops
while the job is paused and moves again as soon as it prints, while `total_duration` keeps running. So
the frozen `print_duration` names the pause and `total_duration` measures it. A print that resumed and
paused again between two looks (pointed out by ReplixCast: a counter of looks misses that) comes back
with a different `print_duration`, so the wait starts over, and a new pause can ring again after an
earlier alarm. The comparison allows 1 s because `get_status` recomputes `print_duration` from the clock on
every read and the float can move in its last digit while paused; an exact `!=` read that as a new pause
and rang a second time ([CrazyIvan on a U1, post 31](https://forum.snapmaker.com/t/44319/31)).
It looks every 5 s and rings once, between `wait` and `wait` + 10 s after the pause
began. Edge left: before the first extrusion `print_duration` does not move, so two pauses then would
read as one.

`notify` is the remote method the notifier component registers (`notifier.py`,
`register_remote_method("notify", ...)`), and `action_call_remote_method` is in the U1 Klipper
(`gcode_macro.py`). The price is one more file to edit (Klipper config) and a pause you made by hand
also rings after `wait`. For a tracker that reads the API instead: `print_stats.exception` carries the
runout code in both cases, and `machine_state_manager.action_code` at `PRINT_REPLENISHING` (131) is a
hint, not a verdict (ReplixCast: it is also set for a reload on the same head and drops to 0 after a
success and after a failure alike). What decides is the print going on: the same `print_duration`
moving again.

## What was tested and what was not

`tests/test_notifier_recipe.py` renders the body with the delimiters Moonraker uses and delivers it
through apprise 1.8.0 to a local ntfy-style server: topic, message and max priority arrive. For the
debounced variant it cuts the macro out of this page and runs it on virtual time with Klipper's
template delimiters, against a model of `print_stats` built from the 2.1.0 `get_status`, at several
timer phases: a pause that resumes before `wait` does not call `notify`; one that stays calls it once,
between `wait` and `wait` + 10 s; a print that resumes and pauses again between two looks restarts the
wait; a pause after an alarm rings again; and the body renders for both a job event and the remote
call. The length of a real refill was measured on a U1 by CrazyIvan
([topic 44319, post 12](https://forum.snapmaker.com/t/44319/12)): 1 min 53 s from the print breaking off
to printing again, in the worst case (the new head primed through the feeder but not loaded). `wait: 150`
leaves 37 s above that, so the alarm comes between 150 and 160 s after a pause nobody recovers from; a
test holds the measured 113 s refill silent. One machine, one measurement: raise it if yours is slower.

Run end to end on Snapmaker's own Moonraker, with a simulated runout (2026-12-01): `tests/twin_notifier.py`
starts [U1 Twin](https://github.com/coo001/u1-twin) ([topic 44609](https://forum.snapmaker.com/t/44609); since 2026-12-02 on 26cc771, whose `--extra-conf` takes the `[notifier]` blocks exactly as pasted from this page, and the test exits 1 on FAIL: rerun gave PASS with a dashboard, rc 1 with none)
with the pinned [u1-moonraker ed7b375](https://github.com/Snapmaker/u1-moonraker/tree/ed7b375) and its
apprise 1.8.0, loads both `[notifier]` blocks of this page pointed at a local `json://` listener, starts a
job, lets the twin trip the e2 runout sensor (print_stats goes printing -> paused) and cancels it. With a
dashboard connected (a websocket `printer.objects.subscribe` open, as Fluidd or a phone app keeps), the
first recipe got `U1 paused: twin_4color_cube.gcode` then `U1 cancelled: twin_4color_cube.gcode`, and the
refill-safe one stayed quiet on the pause and got only `U1 cancelled twin_4color_cube.gcode`: both bodies
render, the events match. **With nothing subscribed, the same run sent nothing at all**: Moonraker logged
`Job state initialized: standby` and never saw the job change. The twin README traces this to the pinned
Moonraker sharing its first `print_stats` snapshot with the status cache
([job_state.py#L43-L85](https://github.com/Snapmaker/u1-moonraker/blob/ed7b375/moonraker/components/job_state.py#L43-L85)).
The cause is one line: job_state keeps the very dict the subscription cache updates in place, so it never
sees the old state. Copying it ([u1-moonraker PR #14](https://github.com/Snapmaker/u1-moonraker/pull/14))
made the same no-subscriber run send `U1 paused` and both `cancelled` messages (2026-12-01, FAIL on
ed7b375, PASS on 9795fa4).
Whether a U1 with no app or browser open behaves the same is not known (the twin simulates Klippy, and
the screen may keep its own subscription), so test the alarm once with every app closed. The
`NIGHT_ALARM` macro half runs in Klipper and was not exercised by the twin.

**Measured on hardware (CrazyIvan, U1 on `2.1.0-paxx12-pr881`, Android phone with ntfy, 2026-12-02):**
a manufactured tangle ended in the printing anomaly report and the phone got the ntfy message a few
minutes later ([post 30](https://forum.snapmaker.com/t/44319/30)). Then a print paused by hand with
Fluidd closed and the PaxxMaker and ntfy apps not running: the phone rang 2 min 33 s after the pause,
inside the 150-160 s window, so the `NIGHT_ALARM` half works with no client connected (it never needs
the paused event). The iPad also got PaxxMaker's own paused notice almost at once with no app open. It was not a Moonraker notifier: `/server/notifiers/list` on
that U1 shows PaxxMaker's three entries on `complete`, `error` and `cancelled` only, none on `paused`
([post 33](https://forum.snapmaker.com/t/44319/33)). It came from PaxxMaker's Server Push: per DanielR1c, who answers for PaxxMaker in that repo (not paxx12 of the firmware), a small
script on the printer that asks for the print status every few seconds and pushes pause and filament runout
through the PaxxMaker server ([paxxmaker-privacy#1](https://github.com/DanielR1c/paxxmaker-privacy/issues/1), via
[post 35](https://forum.snapmaker.com/t/44319/35)). A poll sees the state, not the Moonraker event, so it
says nothing about the event either, and it rings on a pause that an auto refill will clear.
Whether a stock U1 fires the Moonraker `paused` event with no client connected stays unconfirmed on
hardware; the alarm here does not depend on it. It rang a second time 150 s later
([post 31](https://forum.snapmaker.com/t/44319/31)): that was the exact float comparison, fixed above
with the 1 s tolerance and a test on the firmware's clock arithmetic (red before, green after).
With that one line changed, CrazyIvan confirmed on the same U1 that it rings once per pause
([post 38](https://forum.snapmaker.com/t/44319/38)).

Editing `moonraker.conf` on a U1 needs only Advanced Mode (*Settings > Maintenance > Advanced Mode*),
not root access nor the extended firmware (CrazyIvan, forum 44319/22; his own U1 runs the paxx12
extended build `2.1.0-paxx12-pr881`, 44319/28).

**Which file, and what survives.** In Fluidd's *Configuration* tab, create a new file `night_alarm.cfg`
with the two Klipper blocks, and add one line, `[include night_alarm.cfg]`, to the config Klipper
starts from, right under its first line `[include fluidd.cfg]` (anywhere above the `#*# SAVE_CONFIG`
block works). That config is `printer.cfg` on most U1s and `printer_v2.cfg` on the ones whose main MCU
is a gd32h757 (`/etc/init.d/S60klipper`); `http://<printer>:7125/printer/info` names it in
`config_file`. Same idea for Moonraker if you like: the notifier block in `night_alarm.conf` and
`[include night_alarm.conf]` in `moonraker.conf`.
Not at the end of `printer.cfg`: the file ends with the `#*# SAVE_CONFIG` block (`[bed_mesh default]`
in the stock file), and a line after it makes Klipper drop that whole block ("modifications after
header" in `klippy/configfile.py`, 2.1.0; `tests/test_include_placement.py` runs that function on both
stock files). Adding the line to both `printer.cfg` and `printer_v2.cfg` is harmless, only one is loaded.
Restart both services: in Fluidd, *Save & Restart* on any `.cfg` restarts Klipper only, and only
`moonraker.conf` restarts Moonraker, so the notifier shows up only after *Save & Restart* on
`moonraker.conf` (with no change in it, if the block lives in its own file) or a power cycle.
A step-by-step for both firmwares, written by CrazyIvan, is in [post 39](https://forum.snapmaker.com/t/44319/39).
Why a file of its own, from `/etc/init.d/S48setup-lava-env` and `/home/lava/bin/systemUpgrade.sh` (2.1.0):
- Every boot without Advanced Mode (no `/oem/printer_data/.fluidd`) puts each stock config file that
  changed back to the original, so turning Advanced Mode off undoes edits to `printer.cfg`/`moonraker.conf`.
- With Advanced Mode on, edits survive a reboot (CrazyIvan power-cycled to check, 44319/26).
- A firmware upgrade deletes `/oem/.printer_data`, and the next boot copies all stock config files over
  again, Advanced Mode or not. Edits inside `printer.cfg`/`moonraker.conf` are lost; files that are not
  stock (`night_alarm.cfg`) and the Advanced Mode flag stay. After an upgrade, re-add the include line(s).

**On paxx12 extended firmware** (`software_version` in `/printer/info` ends in `-paxx12-...`) skip the
include lines: its stock `printer.cfg` already ends with `[include extended/klipper/*.cfg]` and its
`moonraker.conf` with `[include extended/moonraker/*.cfg]` (overlay `02-firmware-config`, patches
`01-add-klipper-includes` and `01-add-moonraker-includes`). Put the two Klipper blocks in
`extended/klipper/night_alarm.cfg` and move (not copy, one section per name) the notifier block to
`extended/moonraker/night_alarm.cfg`; both live under `printer_data`, which every upgrade keeps, and the
include comes back with the restored stock file, so an upgrade costs nothing
([klipper_includes.md](https://github.com/paxx12/SnapmakerU1-Extended-Firmware/blob/main/docs/klipper_includes.md)).

`tests/test_config_persistence.py` runs that boot function from the 2.1.0 rootfs through the three cases.

Not tested: I do not own a U1, so the alarm itself did not run on a printer. Still to confirm on the
machine: the `NIGHT_ALARM` macro and the pause event. Confirmed on a U1 (CrazyIvan, 44319/24):
`/server/notifiers/list` shows `night_alarm` after the restart.
