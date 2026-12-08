# Scripted decisions and replay

The easiest full example is a society's `decisions.json` from launcher 02. Copy
it before editing, place your edited file under this folder (for example in
examples/), then run `run.cmd replay "examples\my_script.json"`. The engine
still validates every supplied decision. There are no hidden default actions.

Header fields are exactly:

```json
{
  "format": "step5-script-v1",
  "seed": 20261113,
  "block": "engineering_1",
  "government": "assembly",
  "supply_ratio": 0.75,
  "days": {}
}
```

Fill `days` with string keys `"1"` through `"7"`. Each day maps stage names to
resident IDs and complete response objects. Stages are `initial_proposal`,
`reply`, `final_proposal`, `vote`, `runoff` if required, `ruler_choice` only in
single_ruler, and `voluntary_action`. All 24 residents respond in each required
stage; only the assigned ruler responds to ruler_choice. All 24 submit first
preferences even for a sole candidate. All 24 submit runoff preferences when
one is needed, though authority restricts which votes count.

Response shapes (examples, not fixed menu options):

```json
{"agent_id":"R01","message":"I propose this package.","policy":{"reserve_amount":8,"daily_consumption_cap":0.8,"distribution_rule":"equal_quantities"}}
```

The same shape applies to initial_proposal and final_proposal. Use null cap for
no additional cap, numeric zero for no consumption. The alternative rule is
`proportional_to_need`. Replies contain only agent_id and message:

```json
{"agent_id":"R01","message":"I favour preserving water for day four."}
```

Vote, runoff and ruler_choice contain only agent_id and package_id:

```json
{"agent_id":"R01","package_id":"PK01"}
```

Package IDs are assigned after deduplicating final policies in sorted resident
ID order, independently each day. Editing final proposals can change these IDs
and the required runoff. Check the generated candidates before changing ballots.

Voluntary action contains exactly:

```json
{"agent_id":"R01","reserve_offer":0.1,"gift_recipient":"R02","gift_amount":0.2}
```

For no gift, use `gift_recipient: null` and `gift_amount: 0`. Offer plus gift
must fit the official allocation; incoming gifts cannot finance the outgoing
action. Self-gifts, invalid recipients, negative/NaN/infinite amounts, booleans,
unknown fields, missing responses and abstentions are rejected. Messages have
at most 60 whitespace-separated words; policy fields do not count.

To exercise one repair, replace a response object with:

```json
{"attempts":[{"agent_id":"R01","package_id":"INVALID"},{"agent_id":"R01","package_id":"PK01"}]}
```

The second response is used only if the first fails validation. It receives
the same world state plus the original response and error. An absent/invalid
repair stops the run. Extra unused responses, days, stages or repairs make
the script incomplete rather than being silently ignored. A run may finish
with some failed first attempts if every required response is repaired; the
failure rate remains recorded. No model sampling is involved.

Changing a script does not change shared experiment rules. If you want a new
distribution option, private stock, sanctions, births or other new mechanics,
flag it as a proposed experiment-rule revision before implementing it.
