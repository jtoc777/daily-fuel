# Daily Fuel V1 Implementation Plan

**Goal:** Deliver a tiny provider-neutral chat skill that creates and uses a private tracker, with a first Sheets adapter and offline executable examples.

**Architecture:** Public Markdown instructions and schema define behavior. Private storage is selected at setup and validated before data entry. Spreadsheet formulas and a dependency-free reference implementation make arithmetic reproducible.

**Files:** README (entry), SKILL (workflow), schema.json (table contract/formulas), adapters/google-sheets.md (connector setup/actions), daily_fuel.py (pure reference calculations + CLI), tests/test_daily_fuel.py and tests/chat-cases.md (fictional verification), flow.md (diagram), docs/design.md (decisions).

**Spec:** docs/design.md

## Tasks
- [x] Specify exact schemas and minimal onboarding steps; include resumable setup and explicit private-access gate.
- [x] Add deterministic reference tests first, including invalid nutrition, duplicate ID, correction, local date, missing data, week averages, grocery grouping and no-access decisions.
- [x] Implement calculation and record validation; run all tests with Python standard library only.
- [x] Document adapter, explicit write verification and unknown data behavior; inspect formula parity and walk ordinary and interrupted chat cases.
- [x] Review the repository for personal data, secrets, setup pitfalls and tracked files; save a local commit only. Leave actual integration setup and public release separately gated.

## Review focus
- An unknown meal portion does not become an invented measured calorie total.
- A retry after ambiguous tool response cannot append a duplicate entry.
- A day with no food rows or an unfinished log is not a zero-calorie day.
- An interrupted onboarding does not create another private workbook.
- A friend's chat lacking write access never receives a false success message or request for credentials.
- ISO local dates and units stay consistent across storage providers.

**Verification gate:** Native Sheets connector integration passed with a single private synthetic workbook (see verification.md). Public release, install/link setup and fresh-chat onboarding/resume remain pending. Local Python tests validate reference calculations; integration evidence is recorded separately.
