Thanks, that is exactly the kind of correction I could not make without a U1. I changed the page: editing moonraker.conf needs only Advanced Mode (Settings > Maintenance > Advanced Mode), no root and no extended firmware, credited to you.

So step 1 is now just: Advanced Mode on, add the [notifier night_alarm] block, restart Moonraker, open http://<printer>:7125/server/notifiers/list. Whatever that shows is the next useful fact, even an empty list.

One more thing worth knowing when you get to step 4. On a software twin of the 2.1.0 Moonraker, the paused event never fired while no app or browser was connected to the printer; it traces to one line in job_state, which I sent to Snapmaker as u1-moonraker PR #14. The screen on a real U1 may keep its own connection open, so I do not know yet whether a stock printer has the same gap. If you can, run the pause test once with the app, Fluidd/Mainsail and PaxxMaker all closed. If the iPad stays silent that way but rings with a browser open, that is the bug, and your result would be the first hardware confirmation of it.

Page: https://github.com/DesignMaster-Solutions/u1-fixpack/blob/main/docs/alarm-on-pause.md
