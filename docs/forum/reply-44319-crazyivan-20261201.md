Thanks for timing the refill (1 min 53 s, post 12). I had `wait: 120` as a guess, which leaves only 7 s over your worst case, so I raised it to 150 on the page and added a test that holds a 113 s refill silent. The phone then rings between 150 and 160 s after a pause that nobody recovers from, and stays quiet for a refill.

Since you are about to try it, the short version, in order:

1. `moonraker.conf`: add the `[notifier night_alarm]` block (the second one on the page, the one with `events: error, cancelled`) and restart Moonraker. `http://<printer>:7125/server/notifiers/list` should then list `night_alarm`. If it does not, stop there and tell me what it shows, because nothing below works without it.
2. Klipper config: add the `[gcode_macro NIGHT_ALARM]` and `[delayed_gcode night_alarm_watch]` blocks and restart Klipper.
3. iPad: the ntfy app, subscribed to the same topic name as in the `url:` line. That is the answer to "every event or none": this topic only ever receives a pause that outlived a refill, an error or a cancel, so you can let just the ntfy app through your sleep Focus and keep everything else silent.
4. Test with no filament at risk: pause a print by hand and leave it. About two and a half minutes later the iPad should ring once. Resume before that and it should stay silent.

Two honest limits. ReplixCast's point in post 6 applies to an iPad: ntfy on iOS needs an internet connection for the push to arrive right away, even though the printer itself stays in LAN mode. And I still do not own a U1, so yours would be the first real run. Whatever happens at each step, a failure included, is useful: I will write it on the page as measured on hardware, with credit to you.

Page: https://github.com/DesignMaster-Solutions/u1-fixpack/blob/main/docs/alarm-on-pause.md
