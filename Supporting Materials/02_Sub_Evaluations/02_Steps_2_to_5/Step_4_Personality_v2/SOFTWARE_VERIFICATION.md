# Software verification

Verified on 13 November 2026, Windows, Python 3.13.17.

- All 32 offline unit/integration tests passed.
- Windows run.cmd successfully executed verify and preview.
- All four implementation modules passed Python compilation checks.
- Preview counts were checked: 3,760 development decisions per model (22,560 across six); 10,152 confirmation decisions per model (60,912 across six).
- A full-size one-model development report was generated from temporary synthetic choices using 4,000 bootstrap draws in approximately 9.8 seconds on this environment. This is a software benchmark, not a prediction of model runtime. All synthetic artifacts were removed.
- Tests exercised opposition detection, paired original/revised changes, water-versus-other-domain separation, factual errors, neutral wording, answer positions, strict reply parsing, missingness/repairs, source/digest mismatch, stopped-run recovery, frozen confirmation and report-only failure handling.
- All eight recorded v1 evidence/code and shared-rule input hashes still match. No step 5 files were edited.

No real-model v2 development or confirmation run was executed. There are no synthetic choices presented as model evidence. Real compatibility and scientific results remain pending the team's execution.
