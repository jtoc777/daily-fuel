# Daily Fuel for two (web page example)

A shared version of Daily Fuel for a couple counting down to a wedding. It is a single web page that runs as a [Claude artifact](https://claude.ai) and keeps its log in the artifact's own database instead of Google Sheets. It is separate from the main chat workflow: nothing else in this repository depends on it.

## What it does

- Two plates show each person's calories and protein against their own targets.
- Describe food in plain words, or add a photo of a label or plate. Claude drafts entries, and nothing is saved until you check them.
- "They had this too" copies a meal to the other person at 50%, 80%, 100% or a custom portion.
- Tracks water, vegetables, workouts, optional weigh-ins, saved meals, a two-week review and dates on the way to the wedding.
- An optional, unofficial [75 Hard](https://andyfrisella.com/blogs/articles/what-is-75-hard) checklist appears only if you set a start date.

## Set it up

1. In a Claude chat that can create artifacts, attach `index.html` and ask Claude to make it an artifact with these capabilities:

   ```json
   {
     "db": {
       "rules": [
         { "path": "", "read": "admin", "write": "admin" },
         { "path": "data/users/{self}", "read": "interact", "write": "interact" }
       ]
     },
     "user": {},
     "sample": { "images": true },
     "dictation": {}
   }
   ```

2. Open it and fill in **Names, dates and targets** at the bottom.
3. Share the artifact with your partner as an **Editor**. Lower access levels cannot read or save the shared log.

The page opens on Person 1 for the artifact's owner and on Person 2 for anyone else.

## Meal plan

The page includes a small made-up weekly plan with rough nutrition numbers. To use your own, add a `plan.json` beside `index.html` in the artifact, in the same shape as the `plan` value in the page's script. Keep it out of this repository; `.gitignore` already excludes JSON files.

## Privacy

- No log, weights or chat messages are stored in these files. They live in your own artifact.
- The food log is shared by both people. Weigh-ins and recent chat messages are saved under the signed-in account.
- Text and photos you submit are sent to Claude. The page does not keep photos.
- Nutrition numbers are estimates, not medical advice.
