# Replays the U1 top-cover purifier modes (klippy/extras/purifier.py from Snapmaker/u1-klipper)
# with fake fans/reactor to check an end-G-code line that keeps the EXHAUST running 600 s after ASA prints.
# usage: python3 firmware_replay.py purifier.py [sliced.gcode]   (with a file, its own purifier/P3 commands are replayed)
import re, sys, types, logging, importlib.util
logging.disable(logging.CRITICAL)
P = types.ModuleType('purifier')  # the only relative import (pulse_counter) is tach code not exercised here
exec(open(sys.argv[1]).read().replace('from . import pulse_counter', 'pulse_counter = None'), P.__dict__)

class Reactor:
    NEVER, NOW = 9e99, 0.0
    def __init__(s): s.t = 1000.0; s.timers = {}
    def monotonic(s): return s.t
    def update_timer(s, cb, when): s.timers[cb] = when
class Fan:
    def __init__(s): s.speed = 0.0
    def get_mcu(s): return types.SimpleNamespace(estimated_print_time=lambda t: t)
    def set_speed(s, pt, v): s.speed = v
    def get_speed(s): return s.speed
    def get_max_power(s): return 1.0
    def get_status(s, e): return {'speed': s.speed, 'rpm': 1000 if s.speed else 0}
class G:
    def __init__(s, **kw): s.kw = kw
    def _get(s, k, d, **_):
        return d if k not in s.kw else s.kw[k]
    get_int = get_float = get = _get
    def respond_info(s, m): pass
    def error(s, m): return Exception(m)

def purifier():
    p = P.Purifier.__new__(P.Purifier)
    r = Reactor(); saved = {}
    p.reactor = r; p._exhaust_fan = Fan(); p._inner_fan = Fan(); p._power_detected = True
    p._power_enable_pin = types.SimpleNamespace(set_digital=lambda *a: None); p.last_print_time = 0
    p._exhaust_delay_timer, p._inner_delay_timer, p._periodic_check_timer, p._work_time_monitor_timer = 'ex', 'in', 'per', 'work'
    p._inner_last_turn_on_time = None; p.purifier_mode = P.MODE_IDLE
    p._exhaust_fan_state = p._inner_fan_state = P.FAN_STATE_TURN_OFF
    p.config_info = dict(P.DEFAULT_PURIFIER_CONFIG); p.config_path = 'purifier.json'
    p.printer = types.SimpleNamespace(update_snapmaker_config_file=lambda path, info, d: saved.update(info) or True)
    p.print_stats = types.SimpleNamespace(state='printing')
    p.dynamic_fan_control_default = p.dynamic_fan_control = 1; p.desired_critical_min_temp_diff = 3
    p.external_temp_sensor = object(); p.average_temperature = 50.0   # hot chamber right after ASA
    p.preheat_wait_enabled = False; p.cool_check_timeout_interval = 60; p.dynamic_fan_power_adjust_interval = 5
    p.cooling_fan_power_start_increment = 2; p.dynamic_fan_power_decrement = 0.1; p.fan_rpm_fault_threshold = 3
    p._reset_chamber_mode(); p.purifier_mode = P.MODE_IDLE; p.critical_temp_reported = False
    return p, r

def tick(p, r, secs):  # run the periodic mode handler once per second and fire due off-timers
    for _ in range(secs):
        r.t += 1
        {P.MODE_COOL_CHAMBER: p._handle_cool_chamber_mode, P.MODE_HOT_CHAMBER: p._handle_hot_chamber_mode}.get(p.purifier_mode, lambda e: None)(r.t)
        for cb, fn in (('ex', p._exhaust_delay_timer_cb), ('in', p._inner_delay_timer_cb)):
            if r.timers.get(cb, 9e99) <= r.t: r.timers[cb] = 9e99; fn(r.t)

def run(end_line, start=('MODE', 3), p3=None, at_s=(1, 300, 599, 601)):
    p, r = purifier()
    if start == ('MODE', 3): p._setup_hot_chamber_mode(G(MODE=3, DESIRE_TEMP=45, FAN_SPEED=0.6, DELAY_OFF=600))
    else: p._setup_cool_chamber_mode(G(MODE=1, DESIRE_TEMP=45, ALARM_TEMP=51, FAN_SPEED=0.6, DELAY_OFF=0))
    tick(p, r, 30)                                   # printing
    if end_line: p._setup_cool_chamber_mode(G(**end_line)); tick(p, r, 90)   # machine end G-code, then ~90 s of PRINT_END moves/unload
    p.print_stats.state = 'complete'; p._setup_idle_mode(G())                 # PRINT_END: SET_PURIFIER_MODE MODE=0
    if p3 is not None: p.set_exhaust_fan_speed(p3)   # effect seen on the owner's U1: slicer's M106 P3 written after PRINT_END
    out = []
    for at in at_s:
        tick(p, r, at - (out[-1][0] if out else 0))
        out.append((at, p._exhaust_fan.speed, p._inner_fan.speed))
    return out, p.critical_temp_reported, p.config_info

def from_gcode(path):
    # returns the start MODE=3 args, the end MODE=1 args and the last M106/M107 P3 written after PRINT_END
    start = end = p3 = None; ended = False
    for line in open(path, encoding='utf-8', errors='replace'):
        cmd = line.split(';')[0].strip()
        if cmd == 'PRINT_END': ended = True
        elif cmd.startswith('SET_PURIFIER_MODE'):
            kw = {k: float(v) for k, v in re.findall(r'(\w+)=([\d.]+)', cmd)}
            if kw.get('MODE') == 3: start = kw
            elif kw.get('MODE') == 1 and start: end = kw
        elif ended and re.match(r'M10[67]\b.*\bP3\b', cmd):
            s = re.search(r'\bS([\d.]+)', cmd)
            p3 = 0.0 if cmd.startswith('M107') else float(s[1]) / 255 if s else 1.0
    if not ended: sys.exit('no PRINT_END in ' + path)
    if not start: sys.exit('no keep-warm start (SET_PURIFIER_MODE MODE=3) in ' + path)
    return start, end, p3

if len(sys.argv) > 2:
    start, end, p3 = from_gcode(sys.argv[2])
    print('start:', start, '\nend  :', end, '\nP3 after PRINT_END:', p3)
    out, alarm, _ = run(end, p3=p3, at_s=(1, 300, 599, 601, 3600))
    print('(t s, exhaust, inner):', [(t, round(e, 2), i) for t, e, i in out], 'alarm', alarm)
    off = out[-1][1] == 0 and out[-1][2] == 0
    print('exhaust runs 10 min, then everything is off' if off and out[2][1] > 0 else 'everything off at the end' if off else 'EXHAUST NEVER STOPS')
    sys.exit(0 if off else 1)

ok = True
base, _, _ = run(None)
print('stock ASA end      (t s, exhaust, inner):', base); ok &= base[0][1] == 0 and base[2][2] > 0 and base[3][2] == 0
fix = dict(MODE=1, DESIRE_TEMP=0, FAN_SPEED=1.0, DELAY_OFF=600)
got, alarm, cfg = run(fix)
print('ASA + end line     (t s, exhaust, inner):', got, 'alarm', alarm)
ok &= got[0][1] == 1.0 and got[2][1] == 1.0 and got[3][1] == 0 and all(i == 0 for _, _, i in got) and not alarm
pla, _, _ = run(None, start=('MODE', 1))
print('fresh PLA print end (t s, exhaust, inner):', pla); ok &= pla[0][1] == 0
late = (1, 900, 3600)
seen, _, _ = run(None, p3=178 / 255, at_s=late)
print('stock end + P3 S178 :', [(t, round(e, 2), i) for t, e, i in seen]); ok &= round(seen[0][1], 2) == 0.7 and seen[0][2] == 0.6 and round(seen[1][1], 2) == 0.7 and seen[1][2] == 0
stuck, _, _ = run(fix, p3=178 / 255, at_s=late)
print('end line + P3 S178  :', [(t, round(e, 2), i) for t, e, i in stuck]); ok &= round(stuck[2][1], 2) == 0.7
zero, _, _ = run(fix, p3=0, at_s=late)
print('end line + P3 S0    :', zero); ok &= zero[0][1] == 0
print('PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
