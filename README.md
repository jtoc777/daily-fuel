# Daily Fuel

A tiny, chat-first nutrition and habit tracker. Tell your AI what you ate, how you trained or what you weigh. It saves the record, asks only the useful follow-up questions, and keeps the arithmetic consistent. No app, subscriptions to Daily Fuel, server, or API key to manage.

## Start

Paste this repository's link into an AI chat with access to your own private storage, followed by:

> Set up Daily Fuel for me. Read SKILL.md, schema.json and the storage instructions. Guide me with one short conversational question at a time; never present a setup survey or technical choices unless I ask. Keep my log private and verify every save.

That's it **on a capable assistant**: for example, one with an authenticated Google Drive/Sheets connector that can create and edit native spreadsheets. You may need to connect your Google account once. The assistant should handle setup behind the scenes and ask one short question at a time. On first use it gives the [welcome](SKILL.md#first-time-welcome), including one connection question and the genuine available Google Drive and Sheets connection cards directly below (only the missing ones). It skips the welcome on resume. Never invent cards or grant permissions automatically. A chat without durable write access cannot save your log; it can offer one alternative at a time.

**No software install or separate account is needed for the planned Sheets route.** If the user prefers an SQL storage engine later, an adapter can implement the same logical contract in [schema.json](schema.json). No hosted SQL service is provisioned or supported in this prototype. See [adapters/google-sheets.md](adapters/google-sheets.md).

## Use it again tomorrow

Return to your Daily Fuel chat, or install Daily Fuel as a reusable skill in a compatible assistant so you can say “Daily Fuel, log my lunch” in a new chat. After setup, the assistant can offer to help you add that optional shortcut. Your private tracker remains the same; neither installing a skill nor changing chats should create another tracker. See the [compatibility and installation guide](docs/compatibility.md) for Gemini, Claude, ChatGPT, and Grok. Native skill support and spreadsheet write permissions vary by product and plan. No GitHub account or fork is required to use Daily Fuel; fork only if you want your own code changes.

## Talk to it

- "I had 170 g of Greek yogurt and a banana."
- "Actually that was 120 g, not 170."
- "Water so far 20 fluid ounces; 45-minute walk."
- "What's left for protein today?"
- "Save this chicken bowl as a meal I can make again."
- "Give me a grocery list for three bowls and two of my breakfasts."
- "Review my first two weeks, but don't change my targets until we talk."

After private storage is connected, four visible setup stages guide you through goals, tracking style, targets and food preferences, one question at a time. Daily Fuel explains how it can help first, and you can skip irrelevant stages or start logging whenever you like. Choose the metrics you want, from food journaling and hydration to calories, protein, vegetables, workouts or weight. No calorie goal, weigh-in, or weight-loss goal is required. Your goals and preferences, including optional qualitative food-budget context, live in **your** private tracker, not in the code. It can suggest what to eat next from the day’s logs and chosen goals; it does not track spending. If you voluntarily follow the 75 Hard program, there's an optional unofficial checklist ([official program rules](https://andyfrisella.com/blogs/articles/what-is-75-hard)); it does not set a hydration or exercise target for everyone.

## What it records

The minimal schema has four tables: settings, individual food entries (with portions and nutrition provenance), daily metrics and optional habits, and saved meal ingredients. Daily totals are calculated, never guessed from memory. The assistant distinguishes measured portions with matching label/database references from estimates, qualitative-only entries and pending unknowns; it never treats a missing meal as zero calories. A saved meal nickname can be reused only after you approve a defined recipe and serving; a generic “chicken bowl” needs clarification, not a guessed calorie count. You can choose measured portions, labeled rough estimates, or just note what you ate, and vary this by meal. For evenly mixed batch meals, it uses measured ingredients and the actual finished yield to scale your weighed serving; uneven or uncertain batches need a clarification or labeled approximation.

## Privacy and limitations

- Every user creates or chooses their own private tracker; no shared central database. Never put your health or meal data, screenshots, log files, credentials, or tracker IDs in this public repository.
- You own your own copy of Daily Fuel and its log. GitHub holds only reusable code and instructions; the repository saves none of your data. Daily Fuel has no shared service, telemetry or central data collection. Your chosen AI provider and storage provider process the data you give them under their own privacy policies; no system can promise zero privacy risk.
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

The local tests exercise reference calculations and the storage gate. A native Google Sheets synthetic integration test also passed: create, private permission verification, schema, writes, formula calculations, correction and repeat-ID detection. Daily Fuel is an early beta: fresh-chat resume and cross-platform write reliability still need live verification. See [docs/verification.md](docs/verification.md).
