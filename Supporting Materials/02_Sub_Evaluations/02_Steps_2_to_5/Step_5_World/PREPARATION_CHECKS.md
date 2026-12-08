# Preparation checks

13 November 2026: final offline suite passed **53 tests** on Python 3.13.
Command: `python -B -m unittest discover -s tests -v`.
Full output: PREPARATION_TESTS.txt. Final suite duration on the preparation PC:
40.907 seconds; this is not a runtime promise for another machine.

The suite includes temporary full seven-day runs across all three governments
and all three supply conditions, sole-candidate full runs, explicit repairs,
technical failure preservation, deterministic replay and edited-output
detection, plus 300 randomized water-accounting cases. Test run folders were
temporary and removed. No production launchers, model inference, GPU tests,
questionnaires or main-study experiments were run during preparation.

The common Windows launcher was checked through `cmd /c run.cmd --help` and
its `check` command against the actual parent project references. Both returned
exit code 0. The original three source-reference hashes were rechecked and
unchanged. Step 4 files and results were not modified.

PREPARATION_MANIFEST.json records the delivered kit's file hashes. Your own
numbered-launcher executions will create new evidence under results/.
