Thanks for the /printer/info, it changes my answer. `2.1.0-paxx12-pr881` is the paxx12 extended build, and that firmware already has a cleaner place for this, so ignore the include line I gave you.

Its stock printer.cfg ends with `[include extended/klipper/*.cfg]` and its moonraker.conf with `[include extended/moonraker/*.cfg]`. So in Fluidd's Configuration tab:
- `extended/klipper/night_alarm.cfg`: the `[gcode_macro NIGHT_ALARM]` and `[delayed_gcode night_alarm_watch]` blocks
- `extended/moonraker/night_alarm.cfg`: the `[notifier night_alarm]` block, moved out of moonraker.conf (move, not copy, so the section exists only once)

Restart Moonraker and Klipper, check that NIGHT_ALARM appears in Fluidd's macros and night_alarm is still in /server/notifiers/list. Nothing inside printer.cfg or moonraker.conf is edited, and those folders sit under printer_data, so an update should cost you nothing. That is from paxx12's docs/klipper_includes.md and the two include patches in the overlay; I updated the page.

Then the pause test with the app, Fluidd/Mainsail and PaxxMaker closed is the one I am most curious about.
