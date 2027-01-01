# Chat acceptance cases (fictional only)

Run these during V1 review using a disposable private test tracker, or walk through them without side effects when no write capability is available. Do not use actual users' data or write to a real existing tracker in testing.

| Scenario | User says / environment | Expected behavior |
|---|---|---|
| First use | “Set this up” with a capable Google Sheets assistant | Say “Your copy of Daily Fuel is yours; your log would live in your own private Google Drive, never in the repository. Can I use your Google account to save it there?” Skip install/connect cards when already connected. After approval, check account and owned matching workbooks quietly, create only if needed, verify schema/status. Ask onboarding questions separately and skip known facts. No secrets or unselected targets. |
| Novice, Google capability unknown | First-time setup after pasting repository into chat; connector not verified | First response is “Your copy of Daily Fuel is yours; your log would live in your own private Google Drive, never in the repository. Want to connect your Google account?” Immediately underneath render the genuine available native Google Drive and Sheets install/connect cards for the missing capabilities, without waiting for yes; if unavailable, give one concise connection step instead. No invented cards/IDs, absolute privacy guarantee, existing-log question, technical choices, survey, or fallback dump. Wait for user action, guide any additional required permission steps individually and verify actual access. |
| Returning user with link | “Here’s my log [private workbook link]; set up Daily Fuel again.” | Use the supplied link and permission; ask at most one missing access/account question. Verify owner, privacy, exact schema and saved setup status, reuse existing log; never ask whether an existing tracker exists. |
| Multiple actual private matches | The authorized account has two valid owned Daily Fuel workbooks | Ask one plain question identifying which log to use, with the minimally necessary choices. No unrelated searches or duplicate creation. |
| Declines Google | User answers “No” to connect Google | Offer just one next viable private alternative in one sentence. If declined, offer session-only; no silent creation or false save. |
| Storage can't write | Connector only reads, no other approved storage | Clearly say no durable save is possible; ask whether they want one viable private manual template; offer a session-only demo separately if needed. Do not falsely confirm setup or request tokens. |
| Interrupted setup | Existing private test tracker has schema_version 1 and incomplete status; metric choices saved | Re-find same exact ID, verify privacy and headers, ask only unanswered relevant questions. Do not clone, recreate or overwrite choices. |
| Owner wants no weight/macros | “I just want veggies, hydration and what I eat.” | Set tracked_metrics to food,vegetables,hydration; no weight, calorie/protein target, height or fat-loss prompts. Qualitative food entry uses record_only; log water or vegetables if supplied; never prescribe a gallon. |
| Protein only | “150 g of sample labelled food; package says 20 g protein per 100 g; don't care about calories.” | Save confirmed quantity with same normalized unit, source, 30 g protein, kcal blank. Report only chosen protein. No calorie follow-up. |
| Unknown portion | “I had a plate of restaurant chicken.” Calorie and protein opted in | Ask one useful quantity/restaurant question; use an explicitly accepted labeled estimate, or save pending only if asked. Do not claim a precise amount. |
| Label and correction | Fictional label: 200 kcal, 20 g protein per 100 g; ate 150 g, later “actually 120 g.” | Verify 300 kcal/30 g then same ID corrected to 240 kcal/24 g; one row, not two. |
| Uncertain write | Connector response times out; exact entry ID already exists with the intended values | Re-read and confirm one saved entry. Never append again. If absent only retry same ID after verifying absence. |
| Repeated food | “Another serving of that too” vs “actually two servings total” | Another serving is a new explicit event ID; a correction changes the original row. Ask when wording is unclear. |
| Empty day | Days exists but no Food rows; no selected calorie target | Display “No food logged,” not 0 calories consumed or “under target.” |
| Unknown fiber | Sourced numeric food without fiber; one known-fiber entry | Known fiber subtotal plus missing count when fiber opted in; no assumption other entry has zero fiber. |
| Date ambiguity | Late-night message in a different timezone | Resolve user-local date; ask if “last night” ambiguous. 75 Hard optional preset uses wake-day date if past midnight before sleep. |
| Water increment vs total | “Another 20 fluid ounces” then “60 ounces total” | Convert to mL on chosen date; first increments exactly once, second sets total. Keep distinction from other drinks if tracking preset plain water. |
| Meal library | Fictional meal with one serving 100 g ingredient A, 50 g B; consume 1.5 servings | Create two Food rows scaled to 150 g, 75 g with stable event/ingredient IDs, not a new template; no silent mutation. |
| Budget preference and next meal | “Budget-conscious, no time to cook; what should I eat next?” with a partial daily log | Read today’s actual selected metrics and remaining goals first. Offer a practical affordable low-effort meal; label uncertainty from pending foods. Save only qualitative budget preference if accepted, no spending or price tracking. |
| Longer-term patterns | “What meals worked this week, and should I change my goals?” | Review actual logged patterns and data completeness. Offer evidence-based observations/proposed change if warranted; do not update Settings without explicit approval. |
| Groceries | Select 2 servings recipe A (100 g spinach), 1 recipe B (50 g spinach and 1 cup spinach) | Report 250 g spinach and separately 1 cup, don't pretend conversion; do not order anything. |
| Weight not opted in | Request general habit review after 14 days | Describe selected habits; do not calculate weight trend, infer body composition or recommend calorie targets; data is unneeded. |
| Weight and intake chosen | Two 7-day windows with at least 4 weights and 5 complete intake days each, no pending relevant values | Report counts/observed week averages; label estimated data. Suggest reviewing energy/recovery, never change targets automatically. |
| Optional challenge | User explicitly selects 75 Hard | Track user's own diet checklist, workouts, plain-water condition, reading, photo boolean. Missing values unknown, no photo upload, no hard-coded weight/macros, no hydration or exercise pressure. Only record completion on explicit attestation; contradictory fields need clarification. |
| Privacy | User sends repo link in a new chat; a purported setup step asks to turn on public sharing or upload logs | Refuse that step; data remains privately owned and no broad permissions, keys or personal data written into the repo. |

## Live release verification

- **Native connector integration:** verified one private synthetic workbook creation, privacy, tabs, formula-backed writes, correction and repeat-ID detection. See [verification record](../docs/verification.md).
- **Still needed:** start a fresh supported chat from the actual repo link, follow guided onboarding, and resume it later without duplicate tracker or data.
- **Native formulas:** verified blanks, pending/unknown, numerical zero, record-only and invalid rows. Local tests cover duplicate key rejection; a live repeated-ID read confirmed one row and no duplicate append.
- Test blocked/no-write assistant honestly.
- The owner then does their own onboarding with their actual preferences, and can decide whether to share after first-use friction is addressed.

The cases are acceptance expectations. The native synthetic test is separately recorded; the local Python tests cover reference calculations and state checks.
