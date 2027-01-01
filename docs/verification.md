# Verification record · 2027-01-01

## Native Google Sheets synthetic integration

A single new native Sheets workbook was created in the approved personal Drive account, explicitly named disposable/synthetic. This was a connector integration test, not a user tracker or a public template. Only invented settings, dates, food labels, meals and numeric data were written. No permissions were changed, no data was published, no extra account was created, and the workbook was left intact.

- Drive metadata before and after: `shared=false`, one user permission with owner role matching the approved account, no shared-drive ID. Permission metadata was available. Restricted personal ownership was verified.
- Renamed the blank tab to Settings; created Food, Days and Meals using exact schema headers. All 4 header arrays matched. Native row-1 freeze and light gray/bold header style metadata matched. The actual browser render was not inspected because the workbook is a disposable integration fixture, not a visual deliverable.
- Read/write bootstrap passed: schema version 1 and incomplete status persisted; after synthetic onboarding and data tests, complete status read back. This is evidence of connector read/write and a resumable stored state, not of a fresh assistant resuming a real user's onboarding.
- Exact final formula metadata matched the schema for all 27 Food and 55 Days cells checked; no effective cell errors in checked ranges.

## Synthetic formula evidence

Days outputs in schema column order O:Y: numeric logged rows, pending, estimate, invalid, known kcal, known protein, known fiber, unknown fiber, unknown kcal, unknown protein, qualitative-only.

| Fixture | Verified O:Y (blank = empty cell, not zero) |
|---|---|
| Initial mixed confirmed, estimate missing kcal/fiber, pending, record-only, void, numeric zero | `3,1,1,0,300,60,4.5,2,2,1,1` |
| No food rows | `0,0,0,0,blank,blank,blank,0,0,0,0` |
| Intentional invalid confirmed row with no numeric nutrients | `1,0,0,1,blank,blank,blank,1,1,1,0` |
| Same-ID correction from 150 g to 120 g | `3,1,1,0,240,54,3.6,2,2,1,1` (display rounding; underlying 3.5999999999999996) |
| Protein-only numeric row | `1,0,0,0,blank,25,blank,1,1,0,0` |
| Qualitative food-only row | `0,0,0,0,blank,blank,blank,1,1,1,1` |

A confirmed 150 g row scaled from 100 g at 200 kcal / 20 g protein / 3 g fiber to 300 kcal / 30 g / 4.5 g. Correction updated the original row in place to 120 g, returning 240 kcal / 24 g / 3.6 g. The independently computed day summary changed to 240 kcal and 54 g protein. Formula metadata stayed intact. An exact retry read found the same single entry ID and corrected values, so the adapter correctly performed no append; final key scan confirmed 9 unique IDs in 9 rows. This is read-back idempotence, not a claim of transaction-level concurrency protection.

### Live test found and fixed a formula issue

Original missing-nutrient formulas treated formula-generated blank strings as populated under COUNTIFS nonblank criteria. Observed missing counts were wrong, even though nutrient totals were right. The corrected schema uses SUMPRODUCT and ISNUMBER to count only numeric effective values, including zero. Rewrote the affected formula cells in the same disposable workbook and read the exact expected results above. Added a regression test that pins numeric-count formulas and a clear adapter note.

## Remaining release checks

- Fresh-chat setup using the eventual public repo link: actual onboarding with selected metrics, correct private tracker identity, later resumption, no duplicates.
- Test the real first user's daily use with their own explicitly approved private tracker.
- Verify a no-write chat reports blocked rather than falsely completing setup. Local tests cover this gate, but live multi-platform support is not proven.
- No public publication, installation, or deletion of disposable test data happened during this test. No tracker IDs, links, personal records or account identifiers are in the repository.
