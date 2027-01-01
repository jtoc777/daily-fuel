# Daily Fuel flow

```mermaid
flowchart TD
  S([User invokes tracker]) --> C{Verified private tracker already exists?}
  C -->|Yes| V[Check account, ID, schema, and access]
  C -->|No| A{Can assistant create, read and write private storage?}
  A -->|No| F([Explain limitation; offer user-owned copy or session-only demo])
  A -->|Yes| P[/Owner approves private destination/]
  P -->|Declines| F
  P -->|Approves| X[Create tracker and verify privacy/headers/write-read]
  V --> G{Access and privacy verified?}
  X --> G
  G -->|No| F
  G -->|Yes| O{Onboarding complete?}
  O -->|No| Q[/Ask short skippable questions; save and read back/]
  O -->|Yes| T
  Q --> T{What did user ask?}
  T -->|Food| N{Enough portion and nutrition information?}
  N -->|Yes| L[Prepare food row and stable ID]
  N -->|No| ASK[/Ask a concise clarification or offer labeled estimate/]
  ASK -->|Accepted or resolved| L
  ASK -->|Unresolved| W[Prepare pending row if requested]
  W --> R
  L --> R[Write once or correct exact ID in private tracker]
  T -->|Daily metrics| D[Upsert local-date row]
  D --> R
  T -->|Save or log meal| M[Use accepted ingredients and serving multiplier]
  M --> R
  R --> B{Readback matches and totals are reliable?}
  B -->|Uncertain| K[Re-read by same ID before retry]
  K -->|Verified or safe retry| B
  K -->|Blocked| F
  B -->|Yes| U([Report saved data and any uncertainty])
  T -->|Grocery list| J[Calculate quantities from saved meals, no purchase]
  J --> U
  T -->|Review| H[Compare two observed seven-day windows]
  H --> I{Owner approves target change?}
  I -->|Yes| R
  I -->|No| U
```

Legend: rounded = entry/exit; rectangle = process; diamond = decision; parallelogram = user input/approval. Onboarding and all storage operations use the exact private tracker, never the public repository.
