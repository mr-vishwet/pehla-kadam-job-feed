# Pehla Kadam: Jobs + Support (realistic version)

One product, two parts: a match-first fresher job feed and a working
support inbox. One page, `index.html`, vanilla JS, no build step. The
backend is Python stdlib only.

Pehla Kadam is a fictional brand. The logo is an original mark made for
this demo (see below).

## Run it

Static (jobs load from `data/jobs.json`; Support needs a server, see below):

```
python3 -m http.server 8000
```

With the backend API (recommended: same command serves the page and the
API):

```
python3 server.py
```

Then open http://127.0.0.1:8000/.

## Jobs

A switch under the hero headline chooses the feed. It defaults to the
**Pehla Kadam feed**.

### Pehla Kadam feed (default, local)

164 fresher roles cleaned from `data/jobs.json` (325 raw posts, 231 after
dedupe, 164 fresher). Every role carries an honest Fit score: experience fit
(95 for 0–1 years, 85 for 0–2, 70 for 1–3) plus up to 5 for freshness,
capped at 99. The score comes only from the job data. Top Match, Saved and
Applied tabs, the pipeline band, and the city bars (Mumbai 30, Gurugram 27,
Pune 26, New Delhi 25, Bengaluru 23, Hyderabad 18, Remote 15) all use the
local data. Save and Apply are stored on this device only (localStorage).

### Backend API (Engineering backend track)

`server.py` (stdlib `http.server`, no dependencies) serves the page and:

```
GET /jobs                    -> 164 fresher roles, newest first
GET /jobs?city=Pune          -> 26 roles, all Pune
GET /jobs?q=analyst          -> 13 roles, all Data Analyst
GET /jobs?city=Pune&q=analyst -> combined filter
```

`city` is normalised (Bangalore = Bengaluru); `q` is a case-insensitive
substring on the title. The search lives in `jobfeed/feed.py` as
`search(jobs, city=None, role_contains=None, fresher_only=True)`, using the
same fixed cleaning rules as the frontend. When the page is served by
`server.py` the local feed loads from `/jobs`; opened as a static file with
no server, it falls back to loading `data/jobs.json` directly.

### Live jobs (Adzuna India, Arbeitnow Europe)

Real postings, two sources, one switch. The Live jobs feed defaults to
**India (Adzuna)** when the server has Adzuna keys, and to **Europe
(Arbeitnow)** otherwise.

**India (Adzuna).** The server relays Adzuna India (`jobs/in/en`) through
`GET /live-in`. It needs `ADZUNA_APP_ID` and `ADZUNA_APP_KEY` in the
server environment, read at startup only, never logged and never sent to
the browser:

```
ADZUNA_APP_ID=... ADZUNA_APP_KEY=... python3 server.py
```

Get both free at https://developer.adzuna.com/signup: register (about
2 minutes, no card) and create an app. Adzuna's free tier, as published
in its terms and shown in the account: 25 calls per minute, 250 per day,
1,000 per week, 2,500 per month. The free tier is meant for evaluating
the API; commercial use beyond a 14-day trial may need a licence, and
listings must carry Adzuna attribution ("Jobs by Adzuna"), which the
banner does. Without keys, `GET /live-in` answers 503 with an honest
error, `GET /live-status` answers `{"adzuna": false}`, and the page shows
a setup card with the signup link and falls back to the Europe feed
below. India jobs are real Adzuna India postings; worldwide remote jobs
are never presented as India jobs.

**Europe (Arbeitnow).** Real postings fetched in the browser from the
Arbeitnow job board API,
`https://www.arbeitnow.com/api/job-board-api`. The feed is fetched once per
switch to Live and kept in an in-memory session cache; it is never refetched
on a keystroke or a tab switch. The direct browser fetch is tried first;
when the page is served by `server.py` and the browser cannot reach
Arbeitnow at all (a restricted network), the server relays the same live
response once via `GET /live` and the banner says "via this server". A real
answer from the API, including a 429, is never retried through the relay.

What is shown, and what is not invented:

- Title, company, location string, and posted date come from the API
  (`created_at` is Unix seconds). Remote jobs get a Remote pill when
  `remote` is true. Tags are the API's own tags, at most 3 per card.
- **Fit is not scored for live jobs.** The postings carry no experience
  level to score against, so there is no fit ring and no Top Match section;
  cards say "Fit not scored" and the Top Match area explains why in one line.
  This holds for both live sources.
- Apply opens the real posting on Adzuna or Arbeitnow in a new tab, labelled
  "Apply on Adzuna" or "Apply on Arbeitnow". Save works locally, keyed
  `adzuna:<id>` or `live:<slug>`.
- City bars and role chips are derived from the live jobs themselves (top 7
  locations, top titles, real counts), never from the local counts.
- The hero lede and footer ledger show the live count while in Live mode;
  the local 325 / 231 / 164 numbers are never shown as live counts.
- The API's job descriptions are HTML and are never rendered (plain text
  only, no `innerHTML` of API content).

Live source limits: Adzuna India returns up to 50 jobs per call from
the India index; Arbeitnow is a Europe-focused board (Germany-heavy,
mostly on-site; remote is a small share). It has no India fresher roles, so
the Europe feed looks nothing like the local feed; that is the point of
the comparison. The Arbeitnow API is rate-limited to roughly 2 requests
per minute. If it answers 429, the page shows an honest error state with
a button back to the Pehla Kadam feed; it never silently falls back and
pretends live jobs are local. Attribution: live jobs link back to
https://www.adzuna.in or https://www.arbeitnow.com, and the banner says
when they were fetched.

## Profile: resume and skills

The Profile tab in the header holds the job seeker's own data, on this
device only (localStorage key `pk-profile-v1`, never uploaded anywhere):

- **Resume upload.** A file input takes `.pdf`, `.txt` or `.md`. Text
  and Markdown are read in the browser with FileReader. PDFs are read
  with pdf.js loaded from a CDN at the moment a PDF is chosen; if the
  CDN is unreachable or the file cannot be parsed, the page says so
  plainly and asks for the text to be pasted instead. Nothing is ever
  faked: if no text is extracted, no skills are claimed.
- **Skill extraction.** The pasted or uploaded text is matched against a
  real keyword vocabulary: the skills each local role usually asks for
  (see below) plus a curated list of common fresher skills (Excel, SQL,
  Python, Java, JavaScript, HTML, CSS, React, Flutter, Dart, Kotlin,
  Swift, and others). The page shows exactly which skills were found,
  and skills can be added or removed by hand. "Remove resume" clears the
  file data and the skills that came from it; hand-added skills stay.
- **Profile fields.** Optional name, experience level (the same buckets
  as the feed), preferred cities (multi-select from the 7 feed cities),
  skills. Completeness is shown as a plain fraction (fields filled out
  of 4), never a percentage score.
- **Skill-aware matching.** Each local role has a usual-skills list
  derived from its job title in an explicit table in the code (for
  example Data Analyst asks for Excel, SQL, dashboards, data analysis,
  reporting). The UI labels these "Skills this role usually asks for"
  and says they are derived from the job title, not from the feed data.
  With a profile, cards and the detail sheet show "Skills matched: X of
  Y", and Top Match re-ranks by combined fit (existing fit plus up to 10
  for skills: the share of the role's usual skills in the profile,
  times 10). Without a profile, everything behaves exactly as before.

## Support (Gen AI task, inside the product)

The Support tab in the header opens a working inbox of the 200 real
WhatsApp messages from the Beep Gen AI task, in the same page and sharing
the header and logo. Messages are filterable by the 8 intents with real
counts (price 34, stop 33, refund 26, login 25, certificate 24,
job-guarantee 23, payment 19, course-access 16), searchable over the
message text, and each message shows its tag. The 10 draft replies
(M001, M002, M005, M006, M009, M012, M018, M020, M028, M042) appear on
their messages, each with the reply-policy rule it follows.

How automation works (panel in the Support view): tagging is done by
`support/classify.py`, a deterministic rule-based classifier. Rerun it
with `cd support && python3 classify.py` (plain Python 3, no packages, no
API key). Tags were rule-based plus manually reviewed: the 8 messages
matching two intents were read and confirmed, and a random 30-message
sample verified 30/30 correct. Cost as run: $0. The same work by LLM would
be about $0.016 per 1,000 messages on Gemini 2.5 Flash-Lite. No messages
and no replies were invented; the data is `data/tagged_messages.csv` and
`data/support_messages_200.csv`, copied from the Gen AI task folder. The
Google Sheet itself is not created yet; `support/sheet_ready.csv` holds the
three spec columns (`message_id, intent, draft_reply`) ready to import.

## The logo

Pehla Kadam is a fictional brand. The logo is an original mark made for
this demo, redrawn as hand-coded SVG from a reference the user supplied:
a navy footprint, four toe pads arcing over a wide sole, with a white
briefcase cut out of the sole (rectangular body, handle on top, centre
clasp, one seam line), and a yellow `#FFC531` swoosh sweeping under the
sole, the step forward. The full lockup adds "Pehla Kadam" in navy
Familjen Grotesk under the mark, on a mint `#F5F9FB` tile. The header
uses a simplified mark at 30px: footprint only, no briefcase, so it still
reads at that size; the hero uses the full lockup.
Teal `#00BFA6`, yellow `#FFC531`, navy `#182A3E`, mint tile.
It appears in the sticky header (30px) next to "Pehla Kadam" in Familjen
Grotesk, larger in the hero (68px), and as the favicon (SVG data URI).
Standalone files: `logo.svg` (full lockup on a mint tile),
`logo-mark.svg` (simplified mark), and `logo-appicon.svg` (white
footprint + teal briefcase + yellow swoosh on a teal rounded square),
plus PNG app icons `logo-512.png`, `logo-192.png`, `logo-180.png`.
Nothing was copied from any real brand.

## How Fit works

- Local feed: experience fit + freshness, capped at 99, computed from the
  job data only. The formula is printed on the page. With a profile, up
  to 10 more points come from skills (see Profile above).
- Live feed: not scored, for the reason above.

## This is NOT the Beep submission

This folder is extended work built on the practice repo. The exact Beep
submission is the `job-feed-starter` folder (the exact-engineering version),
not this folder. Do not submit this folder as the task answer.

## Tests

`jobfeed/feed.py` keeps the fixed cleaning rules; `search()` is covered by
the same contract the task states. From this folder:

```
PYTHONPATH=/home/hatch/.local/lib/python3.12/site-packages python3 -m pytest -q
```

3 passed. The API is checked with curl (see the `/jobs` examples above);
the frontend is checked in Chromium (local regression 164 / Pune 26 /
analyst 13, save/apply persist after reload, live fetch, Support inbox).
