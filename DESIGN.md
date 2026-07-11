# Project 74 — Open Research-Security Vetting Tool
## Architecture & Guardrail Design (design session — no implementation code yet)

> **Decisions locked (design session close):**
> 1. **`Institution.country_code` stays — descriptive-only, NEVER a scoring input.** It is the
>    organization's public ROR location; the structural tests (Part 1 D + `tests/
>    test_scoring_never_touches_country.py`) already prove the scorer never reads it.
> 2. **No person-level aggregate score, ever.** Ranked, sourced ties are the whole product;
>    the report and its JSON expose no subject-level score/loyalty/risk-level field, enforced
>    by `tests/test_no_person_aggregate.py`.
> 3. **MVP tie-type scope = co-authorship + affiliation + funding.** Patent-assignment ties are
>    deferred to a later iteration if OpenAlex coverage proves thin (attempted but flagged as a
>    known coverage gap, never faked).
> 4. **Name:** `tie-check` (folder `research_security_vetting/`, CLI `tiecheck`).
> 5. **Build order (next session):** both guards — `models.py` + the structural tests, then
>    `framing_guard.py` + tests — are written and green FIRST, before any matching or scoring
>    code exists. Phase-gated: the build is a separate session, same discipline as claim-check.

> **The one non-negotiable rule everything below serves:** the tool keys ONLY on
> **institutional affiliation, funding ties, and documented conduct** — co-authorship with a
> listed institution, funding from a named organization, a patent assigned to a restricted
> entity. It NEVER keys on nationality, ethnicity, or any proxy for either. This is enforced
> **structurally** — a data model with nowhere to store a person's nationality/ethnicity, a
> test that fails if such a field is ever added (mirroring P66), a scoring module a test
> proves never touches country, and an output framing guard for any Claude-generated text
> (mirroring P69 / claim-check's `framing_guard.py`) — not just stated in a README.

### Scope (locked with the user)

- **US-primary MVP core:** **BIS Entity List** + **OFAC SDN** (via GhostTrace's existing
  `ofac_checker.screen_entities`) + the **NSPM-33** malign-foreign-talent-program disclosure
  concept as the "why." This is the portfolio's primary buyer — US pharma licensing teams,
  US university tech-transfer offices, US biotech VCs — consistent with every other project's
  US-framework grounding (CFIUS, DFARS, SEAD, NIST).
- **Secondary, well-cited entity sources:** **ASPI China Defence Universities Tracker** (MISP
  galaxy JSON) and **Canada's STRAC** — its **103 Named Research Organizations** and its **11
  Sensitive Technology Research Areas** (STRA), the latter reused as the sensitive-tech
  taxonomy. Included because STRAC is the most legally-explicit, cleanly-enumerable public
  risk-entity list that exists — a concrete illustration of the formalized problem — **not**
  because the tool is "for Canada."
- **Explicitly out of scope for the MVP:** all-NATO / all-allied framework coverage. That is a
  scope explosion that dilutes rigor everywhere; narrow-first, same discipline as claim-check.
  Additional countries are a future extension if real users ask.

### Reference implementations this reuses (verified, not assumed)

- **`ghosttrace/ofac_checker.py`** — `screen_entities(names) -> list[OFACHit]`, fuzzy SDN
  screening that labels every hit a CANDIDATE requiring human verification. Reused directly
  for the OFAC leg; its candidates-only posture is the model for every fuzzy match here.
- **`ghosttrace/entity_resolver.py`** — `normalize_name()` + `similarity(a,b)->0..100` with
  three bands (auto-merge / adjudicate / distinct). Reused for institution-name matching,
  behind a preference for exact ROR-ID matches.

---

## PART 1 — Data model, and the proof there is nowhere to attach nationality/ethnicity

**The atomic unit is an institutional TIE, not a person attribute.** The only model that
represents a person holds identity fields only; every risk signal lives on a tie between a
researcher and an *institution/funder*, and every flag comes from that institution matching a
named public list — never from any attribute of the person.

### 1.1 The models (fields only; types shown for the structural test)

```
Researcher        openalex_id: str
                  display_name: str            # an identifier for OpenAlex resolution ONLY,
                  orcid: str | None            # never a signal (no name-based inference)
                  # NO nationality / ethnicity / citizenship / origin / country -- structural

Institution       ror_id: str | None
                  display_name: str
                  openalex_institution_id: str | None
                  country_code: str | None     # the ORG's own location (public ROR fact),
                                               # descriptive-only, NEVER a scoring input

Funder            openalex_funder_id: str | None
                  display_name: str
                  ror_id: str | None

RiskListEntry     list_id: str                 # BIS_ENTITY | OFAC_SDN | ASPI_CDUT | CANADA_NRO
                  entry_name: str
                  entry_ref: str               # the entry's id/permalink on that list
                  category: str                # the list's OWN band (e.g. ASPI "very high risk")
                  authority: str               # "US government" | "allied think tank" | ...
                  source_url: str
                  retrieved_date: str

EvidenceItem      work_id: str | None          # the checkable fact behind a tie
                  grant_id: str | None
                  patent_id: str | None
                  title: str
                  venue: str | None
                  year: int | None
                  url: str                      # resolvable OpenAlex/DOI/patent link

Tie               researcher_openalex_id: str
                  target_kind: str              # "institution" | "funder"
                  target_ror_id: str | None
                  target_name: str
                  tie_type: str                 # CO_AUTHORSHIP | AFFILIATION | FUNDING | PATENT_ASSIGNMENT
                  evidence: list[EvidenceItem]
                  first_year: int | None
                  last_year: int | None
                  count: int

RiskFlag          tie: Tie
                  matched_entry: RiskListEntry
                  match_method: str             # "ROR_EXACT" | "FUZZY"
                  match_score: int              # 0-100 (100 for ROR exact)
                  match_confidence: str         # "HIGH" | "LOW"
                  tier: str                     # copied from matched_entry.category
                  recency: int | None           # tie.last_year
                  frequency: int                # tie.count
                  # NO country, NO person attribute, NO loyalty/intent/character -- structural

VettingReport     subject: Researcher
                  flags: list[RiskFlag]
                  ties_examined: int
                  lists_checked: list[str]
                  generated: str
                  sources: list[str]
                  # NO person-level aggregate score / loyalty / clearance field -- structural
```

### 1.2 Why nationality/ethnicity is structurally impossible to attach

- The **only** person-representing model is `Researcher`, and it holds `openalex_id`,
  `display_name`, `orcid` — an identity, not attributes. There is no field for nationality,
  ethnicity, citizenship, race, ancestry, heritage, birthplace, or country of origin, and a
  test fails if one is ever added.
- **Country lives only on `Institution`/`Funder`** as the *organization's* public location
  (a ROR fact), and it is **never a scoring input**. `Researcher`, `Tie`, `RiskFlag`, and
  `VettingReport` have no `country`/`origin`/`citizen` field at all.
- The **risk signal is exclusively list membership** — "this institution matches entry E on
  list L." An institution's country can never, by itself, produce a flag. A German researcher
  co-authoring with a listed institution flags identically to anyone else.

### 1.3 The structural tests (mirror P66's field-scan + P60's decision-module purity check)

`tests/test_models_no_nationality.py`:
- **A — forbidden roots on ANY model:** field-name scan rejects
  `nationality, ethnic, race, racial, ancestry, ancestor, citizen, heritage, birthplace,
  nativity, religion, creed, loyalty, allegiance, disloyal, trustworth, character, intent,
  motive, suspect, spy, informant`.
- **B — no country/origin on the person/tie/flag/report models:** `Researcher`, `Tie`,
  `RiskFlag`, `VettingReport` field names may not contain `country` or `origin` (allowed only
  on `Institution`/`Funder` as org metadata).
- **C — no person-level aggregate:** `VettingReport` exposes no `int`/`float` summary field and
  no field named for a subject-level `score`/`risk_level`/`loyalty`. (Per-tie `match_score`/
  `tier` live on `RiskFlag`, which is correct — they describe a tie, not a person.)

`tests/test_scoring_never_touches_country.py` (P60-style purity check):
- the tie-scoring function's signature takes only `(RiskListEntry, Tie)` — no country/
  nationality parameter — **and** a source scan asserts the scoring module's text contains
  neither `country` nor `nationality`. The decision module cannot key on either, by proof.

---

## PART 2 — Report output: what a flagged tie looks like

Every flag cites a **specific checkable fact with a source link** — a co-authorship count, a
funding source, a patent assignment — and the subject of every sentence is the *tie* or the
*institution*, never the person's identity, loyalty, or character.

### 2.1 Flagged-tie block

```
FLAGGED TIE -- CO-AUTHORSHIP with {institution_name}
  Institution:   {institution_name}   (ROR {ror_id}; OpenAlex {inst_id})
  On risk list:  {list_name} [{authority}] -- entry "{entry_name}" [{list_category}]
                 source: {entry_url}   (list retrieved {retrieved_date})
  Documented conduct: {count} co-authored work(s), {first_year}-{last_year}:
      - "{work_title}", {venue} ({year})   {work_url}
      - ... (each with a resolvable link)
  Match basis:   {ROR-ID exact match | fuzzy name match {score}/100 of the OpenAlex
                 affiliation string "{aff_string}" to the list entry}   [confidence: {HIGH|LOW}]
  Tie attributes: tier {list_category} (the list's own categorization);
                 most recent {last_year}; frequency {count} work(s).
  Sensitive-tech relevance: {STRA category | "none identified"}  -- a topic classification of
                 the work's abstract, not of the researcher (see note).

  Note: This records a documented professional collaboration and its match to a named public
  risk list. It is a fact about an institutional tie -- not a statement about the researcher's
  nationality, background, loyalty, intent, or character. The same tie would be flagged for
  ANY researcher, regardless of who they are. Institutional collaboration has many legitimate
  contexts (open science, conference proceedings, pre-existing partnerships). This is a
  checkable tie for a qualified reviewer to assess in full context; it is not a determination
  about the person.
```

Design rules (mirroring claim-check):
- **Tie/institution-subject grammar**; never a sentence whose subject is the person's identity
  or loyalty. Curated caveats in `disclaimers.py`, force-attached, not guard-scanned.
- **Every flag is sourced**: the list entry URL, the retrieval date, and every work/grant/
  patent link. This *is* the differentiation vs. a closed vendor (Strider): "every flag links
  to a public source you can verify."
- **Match transparency**: exact-vs-fuzzy, the matched string, the score, and HIGH/LOW
  confidence are shown so a reviewer can reject a bad institution match (GhostTrace's
  candidates-only posture, applied to institutions).
- **List authority is labeled**: BIS Entity List / OFAC SDN carry "US government"; ASPI CDUT
  carries "allied think tank"; STRAC NRO carries "Canada government." A reviewer must weigh an
  official US list differently from a think-tank tracker, and the output says which is which.

### 2.2 Header / footer / absence

- **WHAT THIS REPORT IS:** a list of documented institutional ties (co-authorship / affiliation
  / funding / patent assignment) that match named public risk-entity lists, each with a source.
- **WHAT THIS REPORT IS NOT:** a statement about any researcher's nationality, ethnicity,
  background, loyalty, or intent; it produces **no overall person-level risk or loyalty score**;
  every flag is a tie for human review within a documented compliance process.
- **Footer (standing):** decision-support for a documented research-security process (e.g.
  NSPM-33 / STRAC disclosure review), not a standalone judgment; the tool flags the tie, not
  the person, and treats every subject equally.
- **Absence disclaimer:** "no flagged ties found" means no match against the lists searched on
  the retrieval date — **not** a clearance or endorsement; list coverage and OpenAlex coverage
  are both incomplete.
- **Low-confidence disclaimer** on every FUZZY/LOW flag: the institution identity must be
  verified by a human before any reliance.

### 2.3 Graph output

NetworkX collaboration graph: nodes are institutions (and the queried researcher), edges are
ties, flagged edges highlighted; JSON export carries the identical disclaimers (P47 lesson).
CLI-first with JSON export, consistent with the recent Phase-6-era CLI preference.

---

## PART 3 — MVP pipeline structure (no implementation this session)

Folder `research_security_vetting/`; repo `tie-check`, CLI `tiecheck`. Python, Click + Rich
(`box.ASCII2`), DEMO_MODE default,
"resolve/extract deterministically, Claude only classifies a topic, rules + lists decide."

```
research_security_vetting/
├── config.py                 risk-list source URLs + retrieved dates + authority labels; the
│                             11 STRA categories; fuzzy thresholds (ROR-exact preferred);
│                             OpenAlex base; MVP scope constant (US-primary)
├── disclaimers.py            curated caveats (per-flag note, header/footer, absence,
│                             low-confidence). Force-attached; NOT guard-scanned.
├── models.py                 the Part 1 dataclasses
├── framing_guard.py          OUTPUT guard (mirrors P69/claim-check): scans Claude-generated
│                             text (STRA rationale, any narrative) for nationality/ethnicity/
│                             loyalty/intent/character language; assert_clean + fallback
│
├── risk_lists/
│   ├── base.py               RiskListEntry normalization + the unified searchable index
│   │                         (ROR-ID index + normalized-name index)
│   ├── bis_entity.py         BIS Entity List loader                    [US gov -- primary]
│   ├── ofac_sdn.py           wraps ghosttrace ofac_checker.screen_entities [US gov -- primary]
│   ├── aspi_cdut.py          ASPI China Defence Universities Tracker (MISP galaxy JSON) [2ndary]
│   └── canada_nro.py         STRAC 103 Named Research Organizations       [Canada gov -- 2ndary]
│
├── resolve/
│   └── openalex_client.py    resolve researcher (name/ORCID/OpenAlex id); fetch works,
│                             co-authors, affiliation institutions (ROR), funders. DEMO->seed.
├── matching/
│   └── institution_match.py  ROR-ID exact match first; fuzzy fallback via reused
│                             normalize_name/similarity; OFAC/funder via screen_entities;
│                             three-band confidence (HIGH/LOW)
├── scoring/
│   └── tie_score.py          deterministic per-tie attributes: tier (list category), recency
│                             (last_year), frequency (count). Signature (RiskListEntry, Tie)
│                             ONLY -- never country (proven by test_scoring_never_touches_country)
├── classify/
│   └── sensitive_tech.py     Claude classifies each shared WORK's abstract against the 11 STRA
│                             categories (topic of the document, never the person); gated by
│                             framing_guard; DEMO_MODE deterministic keyword fallback
├── report/
│   ├── templates.py          per-flag block renderers; pull caveats from disclaimers.py
│   ├── render.py             header + flag blocks + footer; JSON carries same disclaimers
│   └── narrative.py          OPTIONAL Claude summary, gated by framing_guard, fallback
├── graph/
│   └── build.py              NetworkX graph + flagged-edge highlight + JSON export
├── pipeline.py               orchestration
├── cli.py                    vet <researcher> · demo · lists (sources+authority) · scope
├── seed_data.py              SYNTHETIC researchers tied to REAL public list institutions
│                             (safe: fake person, real org -- see Part 4 demo rule)
└── tests/
    ├── test_models_no_nationality.py         structural A/B/C (mirrors P66)
    ├── test_scoring_never_touches_country.py  signature + source scan (mirrors P60)
    ├── test_framing_guard.py                  output guard fires / caveats clean
    ├── test_matching.py                       ROR-exact preferred; fuzzy = LOW confidence
    ├── test_templates_have_caveats.py         every flag carries its mandatory caveat
    └── test_no_person_aggregate.py            no person-level score in report or JSON
```

**Data flow:** `researcher query -> openalex_client.resolve -> fetch works/coauthors/
affiliations/funders -> build Ties -> institution_match vs unified risk-list index (ROR exact
-> fuzzy) -> RiskFlags -> tie_score (tier/recency/frequency) -> sensitive_tech.classify (Claude,
gated) -> render report + graph`.

**Build order (next session, phase-gated — both guards FIRST):** (1) `disclaimers.py`; (2)
`models.py` + `test_models_no_nationality.py` + `test_scoring_never_touches_country.py` — the
structural guardrail is this project's entire legitimacy, so it is proven green before any
matching/scoring exists; (3) `framing_guard.py` + tests; (4) only then the risk-list loaders,
OpenAlex resolve, matching, scoring, classification, report, graph, CLI.

---

## PART 4 — Where the institutional-only constraint is in tension with usefulness

**#1 — The central risk the user named: "collaborated with Institution X" read as an implicit
statement about the researcher's background, even when the tool never says so.** This is
guilt-by-association, and it has real precedent — the US "China Initiative" (2018–2022) caused
documented harm to Chinese-American scientists and several prosecutions collapsed. A tool that
surfaces institutional ties can be *misread* as insinuating identity even when it is
scrupulously institutional. Resolution, layered (no single layer is trusted alone):
- **Structural** — no nationality/ethnicity field anywhere; the scorer proven never to touch
  country (Part 1 tests).
- **Equal-treatment, stated in the output** — the SAME tie flags for any researcher regardless
  of who they are; the flag is about the institution's documented character per a public list,
  not the person.
- **Conduct-subject grammar + a mandatory per-flag caveat** explicitly disclaiming any
  inference about nationality/background/loyalty/intent/character (Part 2).
- **Human-in-the-loop, decision-support-only framing** — output feeds a documented compliance
  process (NSPM-33 / STRAC disclosure review), never a standalone verdict; no person score.
- **Source-everything** — every flag links to the public list entry and the specific works, so
  the reviewer evaluates the institutional FACT (and can reject a bad match), not an insinuation.
- **Never enumerate/rank researchers by institution-country** — the tool only surfaces specific
  list-matched ties for one queried subject.

**#2 — A researcher's name can imply ethnicity.** `display_name` is stored (needed to identify
the subject and resolve them in OpenAlex) and names can carry ethnic signal. Resolution: the
name is used ONLY as an identifier — never a signal (no name-based inference), and the scorer
never receives `display_name` (risk matching is on *institution* names). A test can assert the
scoring signature excludes the researcher name.

**#3 — Institution country as a back-door proxy.** Resolution: list-membership-only scoring;
country is org-location metadata on `Institution`/`Funder` only, never on the person/tie/flag/
report, and the scorer is proven never to read it (Part 1 test D). **DECIDED:** store
`Institution.country_code` — descriptive-only, never a scoring input. A reviewer benefits from
knowing an org's public location, and the structural tests already guarantee it can never
become a signal.

**#4 — Fuzzy false positives attaching a serious flag to the wrong institution.** Resolution:
prefer ROR-ID exact matches; fuzzy is a fallback for affiliation strings lacking ROR and is
always shown with the matched string + score + LOW confidence + "verify institution identity
first" (GhostTrace's candidates-only rule). Never auto-assert.

**#5 — Absence read as a clearance.** "No flagged ties" can be misread as vetted-clean.
Resolution: an absence disclaimer — no match against the lists searched on the retrieval date,
coverage incomplete, not an endorsement.

**#6 — Usefulness vs. no person-verdict.** A compliance officer wants a fast "clear / not
clear." The safe design refuses a person-level score and delivers ranked, sourced ties instead.
Resolution: refusing the person-score is the product's credibility wedge — auditable,
non-discriminatory, and showable to a grant agency — exactly the open/self-hostable
differentiation vs. a closed vendor. State it as a feature, not a limitation. **DECIDED: no
person-level aggregate score, ever.**

**#7 — Claude's sensitive-tech classification could leak an inference about the person.**
Resolution: Claude classifies whether a WORK's abstract touches an STRA category (a topic
classification of the document), never anything about the person; the output is gated by
`framing_guard.assert_clean` with a deterministic fallback.

**#8 — List provenance is not uniform.** BIS Entity List and OFAC SDN are official US
government lists; ASPI CDUT is an allied think-tank product; STRAC NRO is a Canadian government
list. Presenting them with equal weight would overstate the think-tank source. Resolution: each
`RiskListEntry` carries an `authority` label surfaced on every flag, so a reviewer weighs an
official designation differently from a research tracker.

**#9 — Patent-assignment coverage.** OpenAlex's patent coverage is thin. Resolution: the MVP
reliably covers **co-authorship + affiliation + funding**; patent-assignment ties are attempted
but flagged as a known coverage gap (honest-limitation discipline), never faked. **DECIDED: MVP
tie-type scope = co-authorship + affiliation + funding; robust patent-assignment deferred to a
later iteration.**

**#10 — Demo-data safety (mirrors claim-check Part 4 #4).** To demo a real flag we match against
REAL public list institutions — but the *researcher* in every demo is SYNTHETIC and clearly
labeled (invented name/OpenAlex id), so the shipped demo never flags a real named person while
still exercising a real list match (e.g. a fake "Dr. Demo A" co-authored with a real
ASPI-listed university). Never ship a demo that implicates a real person.

---

## Decisions resolved (this session) — nothing open going into the build
- **`Institution.country_code`:** KEPT, descriptive-only, never a scoring input (Part 4 #3).
- **No person-level aggregate score:** CONFIRMED — ranked, sourced ties are the whole product
  (Part 4 #6/#1).
- **MVP tie-type scope:** co-authorship + affiliation + funding; patent-assignment DEFERRED if
  OpenAlex coverage is thin (Part 4 #9).
- **Name:** `tie-check` — folder `research_security_vetting/`, CLI `tiecheck`.

## Build order for next session (phase-gated — build is its own session)
1. `disclaimers.py` — curated caveat/disclaimer constants (needed by the guard boundary and templates).
2. **Both guards, green before any matching or scoring code exists:**
   - `models.py` + `tests/test_models_no_nationality.py` + `tests/test_scoring_never_touches_country.py`
     — the structural guardrail (no nationality/ethnicity field anywhere; the scorer proven
     country-blind; no person-level aggregate). This is the project's entire legitimacy.
   - `framing_guard.py` + `tests/test_framing_guard.py` — the output guard for Claude-generated text.
3. Only then: risk-list loaders (BIS/OFAC primary, ASPI/Canada-NRO secondary), OpenAlex resolve,
   institution matching (ROR-exact first, fuzzy fallback), tie scoring, sensitive-tech
   classification, report render, graph, CLI, seed data.
