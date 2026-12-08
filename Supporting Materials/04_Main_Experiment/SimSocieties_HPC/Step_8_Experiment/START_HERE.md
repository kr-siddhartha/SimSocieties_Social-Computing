# SimSocieties Step 8 and main experiment

Start in this folder inside the iCloud SimSocieties_New_Version project. Use one live launcher at a time. The kit reads the existing mixed Steps 6 + 7 code and the prepared questionnaire from their project folders.

## Run order

| Script | What you do | What counts as finished |
|---|---|---|
| **00_check_setup.cmd** | Double-click for an offline check. | The archive, configuration, questionnaire, human benchmark and frozen inputs pass. |
| **01_run_step8_pilot.cmd** | Start Ollama and double-click. Wait while it runs the council and lone-ruler simulations and questionnaires. | The pilot report says **3/3 complete**, including the saved assembly. |
| **02_show_pilot.cmd** | Read the matched pilot report. | Verify all three rows, and review their water and questionnaire results. |
| **03_run_main_experiment.cmd** | Once the pilot is reviewed, double-click and enter **RUN**. | **24/24** societies, eight matched sets at 75% supply. |
| **04_show_results.cmd** | Double-click after a launcher has stopped or finished. | Current pilot and main reports, with completed and pending rows. |

The assembly pilot is the completed run named full_20261125T104000Z_712898. It uses seed 20261113 and block mixed_integration_1. The eight fresh main seeds, all planned residents and offices, exact model pins, and content fingerprints are saved in FROZEN_PLAN.json. Keep that file with the paper. The kit uses the same Ollama version that produced the assembly pilot, 0.40.13. Keep that version and the exact local model builds for the comparison.

Each society runs for seven simulated days, verifies the decisions by replay, and scores 96 questionnaires and eight repeats. As a rough budget, allow about 1.5 to 2 hours per completed society based on the assembly. The two pilot runs may take 3 to 4 hours combined, and the 24 main runs about 36 to 48 hours of PC time. These times can vary with the model and with interruptions.

## Matched design

A set uses the same 16 residents, four models, four fixed profiles, water needs and supply schedule in all three governments. Start each society with fresh memories and zero water in the public reserve. The same existing engine controls the daily proposals, discussion, votes, transfers, water balances and private memories.

The council is a uniform random draw from all eligible eight-person councils with two members from each model and two from each profile. The pilot ruler is a separate uniform draw from the 16 residents. The main schedule draws complete lists of seeds, then keeps the first list whose ruler choices give each model and each profile two turns, with two low, four standard and two high needs. Balance is based solely on the planned roster and ruler. All assignments are frozen before new results. Officeholders remain in place for seven days.

## Ruler pilot rounding correction

Run **01_run_step8_pilot.cmd** again. It keeps the saved assembly and council and starts
the ruler at Day 1 with the same pilot seed. Two valid 1.05-unit transfer replies were
rejected because the calculated allocation was represented as 1.0499999999999998.
The new check allows a margin of four representable steps on a positive allocation.
Real overspending still fails. Both completed pilots replayed exactly after this fix.

The first ruler attempt remains in its original folder. Only that recorded failure is
cleared to retry under the corrected code. ROUNDING_REPLAY.json records the two
replays and the engine fingerprints. FROZEN_PLAN_BEFORE_ROUNDING_FIX.json retains
the first plan. The eight main seeds and planned office assignments are the same.

## Recover a run

If an interruption happens during the questionnaire after seven days, reopen Ollama and run the same numbered script again. It checks the saved run and continues the questionnaire for that exact society. Completed societies are skipped. Invalid actions and questionnaires retain the existing one-correction rule. A second invalid answer remains in the audit. An incomplete pilot blocks the fresh main runs.

A simulation that failed before Day 7 keeps the evidence in its own folder. For a logged runtime crash such as a CUDA failure, one fresh attempt at the exact same settings is available. From this folder, use .\run.cmd pilot --retry-runtime c for the pilot council, or .\run.cmd pilot --retry-runtime r for the ruler. For the main study, replace pilot with main and use the printed ID such as 02r. The earlier failed attempt stays on disk. The runner only enables this option for identified infrastructure failures.

## Reading results

Reports are saved under reports\pilot and reports\main. REPORT.md gives the progress and main numbers. The CSV and JSON files record daily water, each checkpoint, the 19 values, gaps from the German reference, and the same-seed differences between governments.

The human reference is the saved 719-person German volunteer sample. The score of an individual value is the average of its three ratings minus the resident's average across all 57. The five-value distance is the mean absolute gap between the society means and the German means. Convergence is that gap after office disclosure, before interaction, minus its Day 7 value. Positive means closer to the reference. The 14 other values and all 19 are saved separately. Language, recruitment and the use of a fixed reference mean limit interpretation.

The paper compares council versus assembly and ruler versus assembly within each seed. A complete main comparison resamples the eight matched sets to show uncertainty. A partial comparison is labelled incomplete and shows the available sets. The eight sets, rather than the individual questionnaire rows, determine how much independent evidence we have. Pilot and main results keep separate reports.

## Other water levels

The main plan is at 75%. Optional extension commands are .\run.cmd extension --supply 100 and .\run.cmd extension --supply 125. Each runs another 24 societies using the same saved schedules. These use separate results and reports. To show one of those reports, run .\run.cmd report --phase s100 or s125 from this folder.

