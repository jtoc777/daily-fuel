# Daily Fuel

A tiny, chat-first nutrition and habit tracker. Tell your AI what you ate, how you trained or what you weigh. It saves the record, asks only the useful follow-up questions, and keeps the arithmetic consistent. No app, subscriptions to Daily Fuel, server, or API key to manage.

## Start

Paste this repository's link into an AI chat with access to your own private storage, followed by:

> Set up Daily Fuel for me using this repository. Read the README, SKILL.md, schema.json and the appropriate storage instructions. Check what private storage you can really create, read and update, ask my permission before creating it, then guide me through the short onboarding. Keep my personal data and credentials out of this repository. Don't claim anything was saved unless you can verify it.

That's it **on a capable assistant**: for example, one with an authenticated Google Drive/Sheets connector that can create and edit native spreadsheets. You may need to connect your Google account once. The assistant will tell you whether it can actually use the connector before proceeding. An ordinary chat with no durable write access cannot install a working tracker just from a link; it can offer a copyable private template or a session-only trial without claiming that your logs persist.

**No software install or separate account is needed for the planned Sheets route.** If the user prefers an SQL storage engine later, an adapter can implement the same logical contract in [schema.json](schema.json). No hosted SQL service is provisioned or supported in this prototype. See [adapters/google-sheets.md](adapters/google-sheets.md).

## Talk to it

- "I had 170 g of Greek yogurt and a banana."
- "Actually that was 120 g, not 170."
- "Water so far 20 fluid ounces; 45-minute walk."
- "What's left for protein today?"
- "Save this chicken bowl as a meal I can make again."
- "Give me a grocery list for three bowls and two of my breakfasts."
- "Review my first two weeks, but don't change my targets until we talk."

The onboarding is deliberately individual: choose the metrics you want, from food journaling and hydration to calories, protein, vegetables, workouts or weight. No calorie goal, weigh-in, or weight-loss goal is required. Your goals and preferences, including optional qualitative food-budget context, live in **your** private tracker, not in the code. It can suggest what to eat next from the day’s logs and chosen goals; it does not track spending. If you voluntarily follow the 75 Hard program, there's an optional unofficial checklist ([official program rules](https://andyfrisella.com/blogs/articles/what-is-75-hard)); it does not set a hydration or exercise target for everyone.

## What it records

The minimal schema has four tables: settings, individual food entries (with portions and nutrition provenance), daily metrics and optional habits, and saved meal ingredients. Daily totals are calculated, never guessed from memory. The assistant distinguishes confirmed label/database values from estimates, qualitative-only entries and pending unknowns; it never treats a missing meal as zero calories.

## Privacy and limitations

- Every user creates or chooses their own private tracker; no shared central database. Never put your health or meal data, screenshots, log files, credentials, or tracker IDs in this public repository.
- Never grant broad permissions just to make setup work, and never paste private keys or passwords into chat.
- Nutrition numbers are estimates even with good labels. The tool supports tracking, not medical diagnosis or guaranteed fat loss. Set reasonable targets with appropriate professional guidance when needed; challenge completion is never more important than safety.
- The public repo includes an optional, dependency-free Python reference calculator and synthetic tests. No Python is required for the Sheets workflow.

## Repository

- [SKILL.md](SKILL.md): chat behavior, onboarding, and logging instructions.
- [schema.json](schema.json): exact tables, fields, spreadsheet formulas.
- [adapters/google-sheets.md](adapters/google-sheets.md): user-owned cloud storage setup and verification.
- [daily_fuel.py](daily_fuel.py): optional offline reference calculations for a private JSON export.
- [tests/chat-cases.md](tests/chat-cases.md): examples and acceptance cases using fictitious data.

For developers, Python 3.9+ with the standard library is sufficient:

```sh
python3 -m unittest discover -s tests -v
python3 daily_fuel.py --help
```

The local tests exercise reference calculations and the storage gate. A native Google Sheets synthetic integration test also passed: create, private permission verification, schema, writes, formula calculations, correction and repeat-ID detection. Fresh-chat onboarding/resume still needs a live trial before public release. See [docs/verification.md](docs/verification.md).
