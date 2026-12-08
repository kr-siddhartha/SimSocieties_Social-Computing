# SimSocieties Step 5 World

Start with START_HERE.md. This is a dependency-free Python 3.10+ scripted engine,
prepared against the three immutable v0.3 project references. It makes no model
calls and changes no files outside its own folder when run from this location.

## Code structure

- `engine.py`: input validation, event-keyed randomness, balanced residents,
  office assignment, policy deduplication, authority/votes/runoffs, capped
  allocation, simultaneous transfers, consumption, storage, spill and Gini.
- `simulator.py`: frozen stage contexts, complete discussion rounds, daily
  transitions, raw action/repair audit, public events, private owner records,
  checkpoints, outputs and incomplete-run handling.
- `scripts.py`: demonstration choices and strict JSON script-file provider.
  Providers choose actions; they cannot change the world state through their
  input copies. A provider receives no other resident's private choices.
- `step5.py`: reference gate, test runner, matched engineering batches, replay
  and saved-output verification.
- `tests/test_world.py`: hand-calculated unit checks, invalid decisions,
  randomized physical accounting, full scripted runs and failure scenarios.
- `reference/`: preparation-time source copies, never rewritten by a run.

No Step 3 code is imported. Step 4 is neither imported nor modified. The action
field names match the current Step 3 interface where applicable, but this kit
does not imply that later integration has passed.

## PowerShell commands

Open PowerShell in this folder, or first run:

```powershell
Set-Location -LiteralPath 'C:\Users\Anvay 4\iCloudDrive\Desktop\Social Computing\SimSocieties_New_Version\Step_5_World'
.\run.cmd check
.\run.cmd test
.\run.cmd demo --seed 20261113
.\run.cmd demo --seed 20261113 --all-supplies
.\run.cmd verify
```

`run.cmd` does not pause; the numbered double-click launchers do. All commands
return nonzero on failure. Do not proceed following a failure.

To verify a particular batch or society folder:

```powershell
.\run.cmd verify 'C:\full\path\to\the\saved\batch_or_society'
```

To replay an exported full explicit script:

```powershell
.\run.cmd replay 'C:\full\path\to\one_society\decisions.json'
```

Each replay creates a new result folder. Replaying identical decisions with the
same config, seed, block and Python version gives the same structured public
events and water records. Wall-clock timestamps differ. `verify` regenerates
the run in a temporary folder, checks the saved source hashes, compares daily
records/public events/private choices/checkpoints/summary/CSV and removes the
temporary copy. It does not rewrite the saved result.

For a new engineering seed, use an explicit integer in `demo`. Keep seed and
block fixed for matched governments. This kit uses one engineering block. It
does not implement the still-unset main-study balanced ruler schedule or claim
that a convenience seed is the final replication design.

Python's standard `random.Random` is seeded from SHA256 of
`[seed, block, stream, event...]`. Population, council, ruler, daily message
order and tie events have independent keys. Government and supply ratio are
excluded from event keys so matched conditions share each event's variate;
the actual tied candidate set can differ. Tied IDs are sorted before mapping
the variate to a package. Python/platform and stream keys are recorded.

## Physical calculations

Available A = previous public reserve + inflow. Chosen stock R is held back.
Release L = A - R. Assigned E is L without a cap, otherwise min(L, 24*C).
Equal allocation gives E/24; proportional allocation gives lambda*need, with
iterative water filling to enforce each finite cap. Allocations can exceed
need; consumption cannot. Unassigned water is retained up to capacity before
contributions. Only excess spills.

Contribution offers share remaining capacity proportionally. Rejected amounts
stay with donors and do not increase submitted gifts. Gifts are simultaneous,
limited to one recipient, and funded only by official allocations. Consumption
is min(need, holding, cap when present). Unconsumed holdings return, again
sharing remaining capacity proportionally; excess spills. No private water
carries overnight. Cumulative shortfall never changes physiology or rights.

Every day and whole run check conservation with absolute tolerance 1e-8.
Strict input validation rejects infeasible decisions without clipping or
rounding. Floating-point summation uses math.fsum where totals are combined;
output JSON/CSV retains unrounded numbers. Tiny representational arithmetic
remainders are treated within the explicit accounting tolerance. Displayed
report errors are formatted for reading; the original numeric error is retained.

R, interim reserve and actual final reserve are distinct. Contributions and
automatic returns are distinct. Spill categories are distinct. Gini is labeled
by stage; an all-zero vector has Gini=0 and `zero_mean=true`. Terminal reserve
is reported as unused stock with no automatic reward or value score.
