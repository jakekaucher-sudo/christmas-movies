# Weekly update: movies.txt

The Fire TV's home app (tv/) downloads `movies.txt` from this repo's `main` branch at most
once a week and uses it for the **Christmas movies A–Z** screen and the **Surprise Christmas
movie** button. A scheduled task rewrites it every week. To do that update:

1. Research every Christmas/holiday **movie** (features, TV movies, specials of 40+ min; no
   series) streaming **right now in the US** as part of a subscription or free with ads on:
   Netflix, Prime Video, Disney+, Hulu, Max, Peacock, Paramount+, YouTube, Tubi, Pluto TV,
   Plex, Apple TV.
   - Included-with-subscription or free-with-ads only; never rent/buy. Prime Video: included
     with Prime only, no channel add-ons. YouTube: free full movies only. Apple TV: Apple TV+.
   - Be complete (hundreds of titles), including Hallmark/Lifetime-style TV movies, streaming
     originals, classics and animated specials.
   - Use current sources (JustWatch / Reelgood service pages, each service's holiday
     collection, articles from the last few weeks). Drop a title from a service if no current
     source shows it there. Never invent titles.
2. Write `movies.txt` in exactly this format, sorted A–Z ignoring a leading The / A / An:
   ```
   # Christmas movies streaming in the US, week of <date>. Title | services
   Elf | Max, Peacock
   ```
   Service names spelled exactly as in step 1, joined by ", ". One line per movie. Keep the
   poster URL (third column, `Title | services | https://...`) of any title already in the
   old file, so step 4 only looks up new titles.
3. Sanity check before committing: every line has a ` | `, only those 12 service names
   appear, no duplicate titles, and the file has at least 100 lines. If the new list is less
   than half the size of the old one, keep the old one and say why.
4. Add posters: `python3 tools/posters.py movies.txt`. It keeps posters already in the file
   and looks up the rest on Wikipedia (needs en.wikipedia.org allowed). If Wikipedia
   rate-limits, it stops early; that is fine, the TV looks up missing posters itself.
5. Commit to `main` ("movies: week of <date>, N titles") and push. No pull request.

Out of season (January 7 – October 31) the list may stay as it is; just confirm it is valid.
