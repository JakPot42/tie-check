# tie-check

**Documented institutional ties matched to public risk lists — never a verdict about a researcher.**

`tie-check` (CLI: `tiecheck`) takes a researcher and reports the documented institutional ties
— co-authorship, affiliation, funding — that match named public risk-entity lists. Each flag
cites a specific checkable fact (a co-authorship count, a funding source) with a link to its
public source.

> **The one non-negotiable rule this tool is built around:** it keys ONLY on institutional
> affiliation, funding ties, and documented conduct. It NEVER keys on nationality, ethnicity,
> or any proxy for either, and it produces **no overall person-level score of any kind**. A
> flagged tie identifies something for a qualified human to review within a documented
> compliance process; **a flagged tie does not indicate wrongdoing.** The same tie would be
> flagged for any researcher, regardless of who they are.

## How the guardrail is enforced (not just promised)

Two structural layers, both proven by tests before any matching or scoring code exists:

- **The data model has nowhere to store a person's nationality/ethnicity.** The only
  person-representing model (`Researcher`) holds identity fields only. Country lives *only* on
  `Institution`/`Funder` as the organization's public location, never on the person/tie/flag/
  report. `tests/test_models_no_nationality.py` (mirroring P66) fails if any such field is added.
- **The scorer is proven location-blind.** `tests/test_scoring_never_touches_country.py`
  (mirroring P60) asserts the tie scorer takes only `(entry, tie)` and that its source
  references neither "country" nor "nationality". The risk signal is exclusively list membership.
- **No person-level aggregate.** The report exposes no score/count/aggregate field, in text or
  JSON — ranked, sourced ties are the whole product. Coverage is a descriptive string.
- **An output framing guard** (`framing_guard.py`, mirroring P69) scans any Claude-generated
  text for person-inference (nationality/ethnicity/loyalty/intent/spy) and rejects it, falling
  back to a deterministic result.

## Scope (US-primary)

- **Core (US):** BIS Entity List + OFAC SDN (via GhostTrace's `ofac_checker` lineage) + the
  NSPM-33 disclosure concept — the portfolio's primary buyer (US pharma licensing, US
  university tech-transfer, US biotech VC), consistent with its CFIUS/DFARS/SEAD/NIST grounding.
- **Secondary, well-cited:** ASPI China Defence Universities Tracker + Canada STRAC (103 Named
  Research Organizations; the 11 Sensitive Technology Research Areas reused as the sensitive-tech
  taxonomy). Included because STRAC is the cleanest enumerable public list — not a pivot to "for
  Canada," and explicitly **not** a NATO-wide scope explosion.
- **MVP tie types:** co-authorship + affiliation + funding. Patent-assignment is deferred (thin
  OpenAlex coverage).

## Usage

```
python cli.py demo                        # every bundled synthetic demo case
python cli.py vet "Dr. Demo A (synthetic)"
python cli.py vet DEMO-A0001 --json       # report + collaboration graph, disclaimers included
python cli.py lists                       # risk-list sources + authority labels
python cli.py scope
```

`DEMO_MODE` is the default (bundled data, no network, no API key). Each flag shows its match
basis (ROR-exact vs. fuzzy), score, and HIGH/LOW confidence, and every fuzzy match is labeled
LOW-confidence "verify the institution identity first" — GhostTrace's candidates-only posture.

## Honest limitations

- **Synthetic demos only.** Every demo researcher is clearly-labeled synthetic (`(synthetic)`,
  `DEMO-` id), tied to *real* public-list institutions — so the shipped demo exercises a real
  list match without ever flagging a real named person.
- **Bundled illustrative risk-list subset.** `risk_lists/seed_entries.py` holds a small, cited
  subset of real public entries; the full lists load via the live path (stubbed here). No ROR
  IDs are fabricated onto real institutions, so demo matches run the honest fuzzy/LOW path;
  ROR-exact HIGH matching is proven with synthetic data in `tests/test_matching.py`.
- **Live paths built but not exercised here.** OpenAlex resolution, live list loading, and live
  Claude classification are written to the portfolio's exception contract but were not run
  against real network calls / an API key in this build; they raise clear errors rather than
  fabricating data.
- **List authority is not uniform** and is labeled per flag: BIS/OFAC are US government lists;
  ASPI CDUT is an allied think-tank product; STRAC NRO is a Canadian government list.

## Tests

```
python -m pytest -q
```

50 tests: the two structural guardrails (no nationality field; scorer location-blind), the
framing guard (person-inference fires, benign work-topic text clean), institution matching
(ROR-exact preferred, fuzzy = LOW), and the report layer (mandatory caveats, disclaimers in
JSON, no person-aggregate anywhere).

Full framing and architecture rationale: [`DESIGN.md`](DESIGN.md).
