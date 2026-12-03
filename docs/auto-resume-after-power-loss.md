# Resume a print on its own after a power blip (no patch)

Asked on the forum: [Automatic resume after power outage](https://forum.snapmaker.com/t/44684). Short
blips leave the U1 waiting for someone to tap *Resume* on the screen, and by the time anyone is home the
bed has cooled. The request: after a user-set wait (1-20 min) for the grid to settle, resume by itself.

## What the firmware already does (read in the source, 2.1.0)

- `klippy/extras/power_loss_check.py`: at boot it reads what the MCUs saved to flash when the power
  dropped, then sends the event `power_loss_check:mcu_update_complete`.
- `klippy/extras/virtual_sdcard.py` validates that saved state on that event and sets `pl_env_valid`,
  which is part of its `get_status` (so a macro reads it as `printer.virtual_sdcard.pl_env_valid`).
- The screen's *Resume* runs the G-code command `SDCARD_PRINT_PL_RESTORE`, registered in the same file.
  It refuses unless the machine is `IDLE`, then `restore_print` puts the bed and every used nozzle back at
  the saved temperatures (`M140` and the extruder loop) and carries on from the saved line.
- The flag goes back to false when the state is cleared: canceling the recovery on the screen
  (`SDCARD_PRINT_PL_CLEAR_ENV`), starting another print (`SDCARD_PRINT_FILE` clears it first) or the
  restore itself.

So the only missing piece is someone calling that command. A Klipper timer can.

## The recipe

{% raw %}
```ini
[delayed_gcode pl_auto_resume]
# seconds the power must stay on before the U1 resumes by itself (60 to 1200 = 1 to 20 min)
initial_duration: 300
gcode:
  {% set sd = printer.virtual_sdcard %}
  {% if sd.pl_env_valid and not sd.is_active %}
    RESPOND MSG="Power stayed on for the wait, resuming the interrupted print"
    SDCARD_PRINT_PL_RESTORE
  {% endif %}
```
{% endraw %}

How the wait works: `initial_duration` starts counting when Klipper starts, which is when the power came
back. Another blip inside the wait reboots the printer and the count starts over, so the print only
resumes after the power has stayed on for the whole wait. That is the "grid stable" period the request
asks for, with no extra state to keep.

To skip one auto-resume, cancel the recovery on the screen before the wait ends (that clears
`pl_env_valid`, and the timer then does nothing). Starting another print does the same.

Install it like the alarm recipe: in Fluidd (Advanced Mode on), a new file `pl_auto_resume.cfg` with the
block above and `[include pl_auto_resume.cfg]` right under the first line of `printer.cfg` (or
`printer_v2.cfg`, whichever `/printer/info` names), never after the `#*# SAVE_CONFIG` block. On the paxx12
extended firmware put the file in `extended/klipper/` and skip the include. Details, and what a firmware
upgrade keeps: [alarm-on-pause.md, "Which file, and what survives"](alarm-on-pause.md).

## Before you turn it on

- The printer heats up and moves with nobody in the room. Only use it where that is acceptable.
- The resumed print starts from where the flash says it stopped, on a bed that cooled during the outage.
  If the part lifted, the U1 will print on top of it. A short wait keeps the bed warmer; the request's
  case (blips of a few seconds) is the one this suits.
- A wait shorter than the boot itself makes no sense: the flag is set only after the MCUs answer.

## What was tested and what was not

`tests/test_auto_resume_recipe.py` cuts the block out of this page and renders it with Klipper's
template delimiters against `virtual_sdcard` status dicts: it calls `SDCARD_PRINT_PL_RESTORE` only when
`pl_env_valid` is true and no print is active, and the wait sits inside 60-1200 s. It also reads the 2.1.0
firmware tree, when present, to check the names the recipe depends on: `pl_env_valid` in `get_status`,
the command registration and the temperature restore in `restore_print`.

Not tested: a real power cut on a U1. Whether the screen keeps showing its recovery dialog after the
timer already resumed is not known.
