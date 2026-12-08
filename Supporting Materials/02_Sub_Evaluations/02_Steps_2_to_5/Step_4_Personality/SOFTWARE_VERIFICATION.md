# Software verification

Verified on 13 November 2026 using Python 3.13.17 on Windows.

- The 23 offline unit/integration tests passed.
- The Windows `run.cmd` launcher successfully ran both `verify` and `preview`.
- Python compilation checks passed for all three implementation modules.
- Preview generation confirmed 260 development decisions per model, with balanced profiles, answer orders and approval directions.
- Tests covered known positive and reversed effects, a position-only responder, missing first replies, repairs, duplicate analysis rows, local-address restrictions, model-digest mismatch, interrupted-run recovery, frozen confirmation/resume behavior and prevention of a second confirmation attempt under the same protocol/model.

Fake model responses were used only in temporary offline test folders, which were removed after the tests. They are not included as model evidence. The preview contains questions, not results.

**No real-model personality pilot, confirmation run or society simulation was executed.** This package is ready for the team's own execution. Model compatibility, actual prompt effects and scientific conclusions remain to be established by those runs.
