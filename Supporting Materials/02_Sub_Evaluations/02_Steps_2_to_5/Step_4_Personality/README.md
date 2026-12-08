# Step 4: prompted-disposition pilot

Start with [START_HERE.md](START_HERE.md) for the numbered launchers and installation/run instructions.

Read [HOW_THE_TESTING_WORKS.md](HOW_THE_TESTING_WORKS.md) for a detailed plain-language explanation of the questions, scoring, expected output, uncertainty and interpretation.

Read [LITERATURE_AND_DESIGN.md](LITERATURE_AND_DESIGN.md) for the claim-to-source mapping and the limits of the published backing.

`step4.py` is the entry point, `battery.py` constructs the authored scenarios and profiles, and `analysis.py` calculates matched contrasts and writes reports. The package uses Python 3.10+ and local Ollama, without third-party Python dependencies. It does not modify Step 3 or download models.

The implementation can be verified offline. Real-model Step 4 evidence is pending your runs. No included example or software test is a psychological result.
