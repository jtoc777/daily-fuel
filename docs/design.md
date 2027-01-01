# V1 design

Daily Fuel is a small open-source, chat-first personal nutrition and habit tracker. The public repository contains only the reusable workflow, data contract and synthetic examples. The private tracker belongs to each user.

## Decisions

- **Jan 1, 2027:** optimize first for low-friction setup from a pasted GitHub URL and a chat assistant, not a custom app or commercial service. Every user owns their own data and settings. The project owner will be the first test user, not a hard-coded template.
- **Jan 1, 2027:** Google Sheets is the first V1 storage adapter to minimize setup friction; SQL can be considered later. Use a provider-neutral logical schema so a future storage adapter does not change the chat experience. Do not require an account, API key or server beyond what the user's assistant can securely and already support.
- **Jan 1, 2027:** general nutrition/habit tracking; weight, calorie goals, protein, hydration, vegetables, workouts and other metrics are individually optional. Suggest hydration without a universal quantity. 75 Hard is a strictly optional unofficial checklist preset, not the product identity.
- **Jan 1, 2027:** budget is optional qualitative meal-planning context only (shoestring/budget-conscious/flexible), never spending tracking. Meal suggestions use current-day logs and remaining selected goals; longer-term review can propose adjustable targets, never change them without approval.
- Onboarding asks personal questions rather than putting anyone's answers in the repo. Ask only those necessary to start; learn preferences incrementally.
- The assistant reads/writes only the authorized private tracker. No public-sheet sharing, publication, credential handling, automated messages, or account changes. If the assistant cannot verify a durable write, say so.
- Calories and protein are measured or sourced estimates. Pending portions and unknown nutrients stay unknown. Do not treat a calorie estimate as a prescription or automatically change targets.
- No front end, custom dashboard, backend server, account management, wearable integration or nutrition API dependency in V1.

## Design alternatives

- Local SQLite: almost no setup for coding agents, but no guaranteed mobile/cloud accessibility. Future adapter if wanted.
- Hosted SQL (e.g. PostgreSQL): good constraints and queries, but onboarding requires connectivity, auth and a private database. Future adapter if the friction can be removed.
- Private Google Sheet: easiest provisional route for assistants with authenticated create/read/write permissions; ordinary chat may not have those tools. The setup explicitly tests them before it claims success.
- Chat-only: useful for a single conversation, not a reliable cross-chat durable tracker. Do not label this as a completed setup.

## Acceptance

1. Paste one URL and the setup prompt; assistant follows the repo instructions and either creates a private verified workspace or states the limitation without asking for secrets.
2. Log a clear food entry and clarify or hold an ambiguous one; save against a unique ID, avoid duplicate retries, correct entries rather than double-count.
3. Save daily weight, hydration, workouts and optionally other habits; track day-complete status explicitly. Retrieve daily totals and distinguish incomplete data from zeros.
4. Save meal templates, multiply portions when logged, and produce a grocery list from selected meals.
5. Where selected, review two seven-day windows of observed weight and complete intake logs; label uncertainty, don't overreact to one day, never silently alter targets.
6. Private data remains separate from public code. Tests use invented examples only; publication is a distinct later step.

## Measure the trial

During the first week, the owner can note logging duration and avoidable clarification questions in their private tracker. At the two-week review, ask whether the tool helped them log consistently without becoming another chore. Success is quick trusted logging, not a particular weight-loss result.
