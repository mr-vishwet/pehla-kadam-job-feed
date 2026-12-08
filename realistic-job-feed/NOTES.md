1. Broke: city aliases were case-sensitive, so Bangalore stayed Bangalore.
2. Broke: min_years took the last number, so "0-2 yrs" counted as 2 years.
3. Broke: dedupe was case-sensitive and kept ?utm_source=feed copies as new posts.
4. Changed: alias lookup on the lowercased city; min_years takes the lowest number.
5. Changed: dedupe key is lowercased company + title + normalised city; URLs ignored.
6. Changed: frontend is one file, index.html, vanilla JS, same cleaning rules as feed.py.
7. Changed: count is computed from data/jobs.json, never typed in (325 / 231 / 164).
8. Changed: Profile tab adds resume upload (local only), skill extraction from resume text, skill-aware fit up to +10; Live mode adds India jobs via Adzuna (/live-in, keys in env only) with Europe (Arbeitnow) fallback and an honest setup card without keys.
9. Threw away: the Hallmark Cobalt theme and the Bold Brutal cream theme.
10. Threw away: view transitions on the feed (Top Match titles overlapped during crossfade), and the header briefcase at 30px (footprint-only mark now).
