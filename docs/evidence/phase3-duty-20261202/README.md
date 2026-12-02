# Phase3 motor ramp: executed firmware regression

The [PR #39](https://github.com/Snapmaker/u1-klipper/pull/39) fix changes `max` to `min`
in the feeder's phase3 retry duty ramp. The previous evidence computed the numbers separately.
This test executes the firmware's own phase3 `try/except/finally` and following exhaustion
check, extracted by AST, with simulated wheels, G-code, motor, reactor and toolhead.

## Reproduce

From the repository root, using Python 3:

```sh
python3 tests/prove_phase3.py /tmp/phase3-proof
cd /tmp/phase3-proof/mutation
U1_PHASE3_MUTATION=1 mutmut run --max-children 2
U1_PHASE3_MUTATION=1 mutmut results --all true
```

Use a new output directory for each run. The runner fetches immutable revisions and records
their SHA-256 hashes in [manifest.json](manifest.json). The mutation run used mutmut 3.8.1.
The extracted AST is compared before and after adding mutation-scope comments.

## Observed results

| Source | Result |
|---|---|
| Stock `7ac453b50fe6779b2ec0b759038a17da5e6d671d` | Six test methods run; eight assertion failures including subtests. First retry requests 1.0 instead of 0.85. [Full output](stock.txt) |
| Fixed `04ff73b5698b30372b5e5e1c1cc50f3f99ea13df` | Six test methods pass. [Full output](fixed.txt) |
| Scoped mutation campaign | 18 generated, 18 killed, zero survivors/timeouts/skips. [Results](mutmut-results.txt) |

The tests observe motor direction, duty and period on seven exhausted retries: duties
0.85, 0.90, 0.95, 1.0, 1.0, 1.0, 1.0; periods 0.1, 0.1, 0.1, 0.1, 0.1, 0.12, 0.13 seconds.
They also cover hard/soft filament, either encoder reaching two counts, one count being
insufficient until the next extrusion, immediate success without a motor pulse, and motor
failure returning the channel to neutral with exception code 51.

Mutation scope: duty initialization, duty update, the `retry < 5` branch and the motor call.
The period expression is preserved as shipped, not endorsed as physically correct. The stock
red run separately proves detection of the original `max` defect; generated mutants do not
necessarily include that exact replacement. The error log in the passing run is the deliberately
injected motor failure.

## Limits and competition criterion

No U1 hardware, MCU, actual motor, thermal behavior or filament movement was exercised.
Earlier loading phases and coil sensing are outside this harness. A Python block-level pass
does not establish full firmware or physical safety. No printer is flashed by these commands.

This evidence supports Technical Depth & Explainability (regression outcomes and boundary
conditions) in [Innovation Fund Phase 2](https://forum.snapmaker.com/t/43732).
Physical U1 validation under Project Completeness remains outstanding.

Submission-readiness audit: Ready for this narrowly worded regression evidence; not a claim
of completed hardware validation. Source revisions, test counts, mutation scope and limits
match the stored outputs. No new prize, acceptance or payment is claimed.
