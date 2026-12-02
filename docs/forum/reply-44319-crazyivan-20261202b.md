Good news that night_alarm shows up. Both answers came out of the 2.1.0 firmware itself (the boot script `/etc/init.d/S48setup-lava-env` and `systemUpgrade.sh`), so here is what it does rather than a guess.

**Which file.** In Fluidd's Configuration tab, create a new file `night_alarm.cfg` and paste the `[gcode_macro NIGHT_ALARM]` and `[delayed_gcode night_alarm_watch]` blocks into it. Then open `printer.cfg` and add one line right under its first line `[include fluidd.cfg]`:

```
[include night_alarm.cfg]
```

Restart Klipper. One check first: a U1 whose main MCU is a gd32h757 starts from `printer_v2.cfg` instead, so open `http://<printer>:7125/printer/info` and add the line to whichever file `config_file` names.

**Surviving an update.** On every boot without Advanced Mode, the U1 puts any changed stock config file back to the original; with Advanced Mode on it leaves them alone, which is why your power cycle kept the change. A firmware update is different: it clears a flag and the next boot copies all the stock config files over again, Advanced Mode or not. So edits inside `printer.cfg` and `moonraker.conf` are lost, while a file of your own like `night_alarm.cfg` stays, and so does Advanced Mode. That is the reason for the separate file: after an update you re-add the one include line, nothing else. You can do the same on the Moonraker side (notifier block in `night_alarm.conf`, `[include night_alarm.conf]` in `moonraker.conf`), so an update costs you two lines.

I ran that boot function from the 2.1.0 rootfs through the three cases (no Advanced Mode, Advanced Mode, after an update) and put it on the page with the test: [alarm-on-pause.md](https://github.com/DesignMaster-Solutions/u1-fixpack/blob/main/docs/alarm-on-pause.md). Not run on a printer, so when your next firmware update lands, telling me what you find would confirm it.
