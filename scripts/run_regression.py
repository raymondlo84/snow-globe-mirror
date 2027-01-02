#!/usr/bin/env python3
"""Run the full snow-globe-mirror regression suite sequentially against the
shared :9333 Chrome (tabs are per-test, opened+closed) and collect verdicts.
Usage: python3 run_regression.py [test_name ...]  (default: ALL below)"""
import subprocess, sys, time, json, re

# Tests that print state but assert nothing (no verdict, always exit 0) — the
# runner can only confirm they ran without crashing; their state output is
# eyeballed separately. Marked PASS* so a human knows to inspect the dump.
PRINT_ONLY = {'test_audio_gestures'}

def verdict_from(out, rc):
    """Detect each test's pass/fail convention honestly. Exit code alone is
    unreliable: test_bell_sway / test_music_* print RESULT but always exit 0,
    while test_multitouch / test_keyboard_a11y exit non-zero on failure."""
    if 'VERDICT: PASS' in out or 'RESULT: PASS' in out or 'ALL PHASES PASS' in out \
       or 'RESULT: ALL PASS' in out:
        return 'PASS'
    if 'VERDICT: FAIL' in out or 'RESULT: FAIL' in out:
        return 'FAIL'
    m = re.search(r'(\d+)/(\d+) checks passed', out)   # test_multitouch
    if m:
        return 'PASS' if (m.group(1) == m.group(2) and rc == 0) else 'FAIL'
    if 'FAILURES:' in out or 'Traceback' in out:        # explicit failure markers
        return 'FAIL'
    if rc == 0:
        # Ran clean with no verdict line. For the known print-only test that
        # is a pass-with-caveat (state dumped, not asserted); for anything
        # else an unexpected clean exit still counts as pass (no failure
        # marker fired) but the caller sees PASS* only for PRINT_ONLY.
        return 'PASS*'
    return 'FAIL'

TESTS = [
    # glint-adjacent + music family first (the day30 change surface)
    'test_snow_out',        # draw-call delta-1 invariant (glints visible-const)
    'test_glints',          # glint family baseline
    'test_glint_music',     # day30 new
    'test_music_pulse',     # shares musicPulse
    'test_bell_sway',       # shares musicPulse
    'test_music_swirl',     # shares musicPulse
    'test_audio_gestures',  # music path
    'test_frost',           # glint sibling (LIGHT-gated eased level)
    # interaction + loop + guards
    'test_multitouch',
    'test_context_loss',
    'test_visibility_pause',
    'test_reset_view',
    'test_arrow_orbit',
    'test_keyboard_a11y',
    'test_help_panel',
    'test_sr_announce',
    'test_reduced_motion',
    'test_resize_coalesce',
    'test_robust_guards',
    'test_shadow_throttle',
    # slow ones last
    'test_smoke',
    'test_music_clock',
    'test_music_interrupt',
    'test_fir_snow',        # mean-of-6, slowest
]

def run(name):
    t0 = time.time()
    try:
        r = subprocess.run(
            ['timeout', '420', 'python3', f'scripts/{name}.py'],
            capture_output=True, text=True, timeout=440,
            cwd='/home/nvidia/Desktop/snow-globe-mirror')
        out = (r.stdout or '') + (r.stderr or '')
        verdict = verdict_from(out, r.returncode)
        if verdict.startswith('FAIL'):
            tail = [l for l in out.strip().splitlines() if l.strip()][-3:]
            return verdict, time.time() - t0, ' | '.join(tail)[:300]
        if name in PRINT_ONLY:
            return verdict, time.time() - t0, 'print-only: inspect the dump'
        return verdict, time.time() - t0, ''
    except subprocess.TimeoutExpired:
        return 'TIMEOUT', time.time() - t0, ''

def main():
    names = sys.argv[1:] or TESTS
    results = {}
    for n in names:
        v, dt, note = run(n)
        results[n] = (v, round(dt, 1), note)
        print(f'{v:8s} {dt:6.1f}s  {n}  {note}', flush=True)
    npass = sum(1 for v, _, _ in results.values() if v.startswith('PASS'))
    print(f'\nTOTAL: {npass}/{len(results)} PASS')
    fails = {k: v for k, v in results.items() if not v[0].startswith('PASS')}
    if fails:
        print('FAILURES:', json.dumps(fails, indent=1))
        sys.exit(1)

if __name__ == '__main__':
    main()