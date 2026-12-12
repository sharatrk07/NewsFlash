# NewsFlash ⚡

News with a mood. NewsFlash shows today's headlines, gives each story a short **flash summary**, and estimates how it *feels* on a **1 to 10 scale** (😭 sad → 🤩 happy). You can filter by mood, share or save stories, and read a **5-minute briefing** of the day.

It started as a plain news-category project (React plus a Flask summarizer on my machine) and was rebuilt as a single deployable app with a TypeScript front end and a lightweight Python API.

**Live demo: https://news-flash-sharatrk07s-projects.vercel.app**

![Front page](docs/home.png)

## What it does

- **Two regions:** India (default) and US, remembered between visits.
- **Mood score 1 to 10** for every story, with an emoji and a plain label (Heartbreaking, Gloomy, Just the facts, Good news, Pure joy). A mood filter and a "Good news only" switch let you pick what you read.
- **Flash summary** of any story: three sentences taken from the article text, plus a mood meter, share and save buttons, and a clear **source line** (publisher, publish time).
- **5-minute briefing:** five stories from five topics, two sentences each, with an overall mood.
- **Full story links** on every card go to the original publisher.
- **Share:** native share sheet on phones, or copy link, WhatsApp, X, Telegram and email.
- **Saved stories:** kept in your browser, grouped into collections, exportable as CSV, with a "reading mood" summary of what you saved.
- **Search** (press `/`), topic pages, dark and light themes, loading skeletons, error states and a notice when backup feeds are in use.

| Flash summary | 5-minute briefing |
| --- | --- |
| ![Summary](docs/summary.png) | ![Briefing](docs/briefing.png) |

![Light theme](docs/light.png)

## How it works

```
React + TypeScript (Vite)  ──/api──►  Python functions (Vercel)
                                         ├─ news.py      headlines and search
                                         ├─ home.py      all topics for the front page
                                         ├─ summarize.py read an article and summarize it
                                         ├─ briefing.py  5 stories + summaries
                                         └─ _lib/        shared code (no endpoint)
```

- **News sources.** India uses RSS feeds (The Hindu, BBC India) because NewsAPI's free plan returns no Indian headlines. The US uses NewsAPI and **falls back to NPR and BBC RSS** if the key is missing, the daily limit is reached or the service is down. Search uses NewsAPI and falls back to filtering the RSS feeds. Results are cached for 30 minutes, and responses carry CDN cache headers, to stay inside the free 100 requests a day.
- **Summaries.** Extractive: the article text is split into sentences and ranked with TF-IDF and TextRank (numpy only), with a bonus for the opening sentences and a check that avoids repeats. Page furniture (menus, "Updated -", comment notices) is filtered out. If a page cannot be read, the publisher's own preview is used and the app says so.
- **Mood.** VADER sentiment plus a small news-specific word list, scored per sentence and mapped to 1 to 10. Capitalised names and game or film titles (for example *Resident Evil*) are ignored so they do not read as sad.
- **Safe fetching.** The summarizer only opens public http and https addresses, checks every address a host resolves to, re-checks every redirect, and caps download size and time, so it cannot be pointed at private networks (SSRF).

## Limits (honest ones)

- The mood is **an estimate from wording**. It can miss sarcasm or context, and it measures the tone of the text, not whether an event is good or bad. The app says this next to every score.
- Extractive summaries pick sentences from the article; they do not rewrite it. Paywalled pages fall back to the preview.
- The first load of a briefing can take several seconds while articles are fetched.

## Run it locally

Needs Node 18+ and Python 3.10+.

```bash
npm install
pip install -r requirements.txt
cp .env.example .env.local      # optional: add your NewsAPI key
npm run api                      # terminal 1: API on http://127.0.0.1:8787
npm run dev                      # terminal 2: app on http://localhost:5173
```

Without a key everything still works through the RSS feeds. Never commit your key; `.env.local` is git-ignored.

```bash
npm run lint && npm test && npm run build    # front end
python -m pytest                              # API
```

## Deploy on Vercel

1. Import the repository in Vercel (the Vite preset is detected automatically).
2. Add the environment variable `NEWSAPI_KEY` (optional; get a free key at newsapi.org).
3. Deploy. `vercel.json` sets the single-page-app rewrite and a 30 second limit for the Python functions.

## Project layout

```
api/            Vercel Python functions and shared code in api/_lib
scripts/        local API server for development
src/            React + TypeScript app (pages, components, lib)
tests/          pytest tests for the API
docs/           screenshots
```

## Language mix

| Language | Share of code |
| --- | --- |
| TypeScript (app and tests) | 46% |
| Python (API and tests) | 45% |
| CSS | 9% |

## Tech

React 19, TypeScript, Vite, React Router, Vitest, Python (requests, BeautifulSoup, numpy, vaderSentiment), pytest, GitHub Actions, Vercel.
