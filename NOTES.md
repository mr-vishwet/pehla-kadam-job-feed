1. Broke: city aliases were case-sensitive, so Bangalore stayed Bangalore.
2. Broke: min_years took the last number, so "0-2 yrs" counted as 2 years.
3. Broke: dedupe was case-sensitive and kept ?utm_source=feed copies as new posts.
4. Changed: alias lookup on the lowercased city; min_years takes the lowest number.
5. Changed: dedupe key is lowercased company + title + normalised city; URLs ignored.
6. Changed: frontend is one file, index.html, vanilla JS, same cleaning rules as feed.py.
7. Changed: count is computed from data/jobs.json, never typed in (325 / 231 / 164).
8. Changed: theme is Hallmark Cobalt, industry palette: near-white paper, slate ink, cobalt blue for action only.
9. Threw away: Bold Brutal cream theme, a dark Departure Board direction, and a blue-gradient app skin.
10. Threw away: salary, job type and applicant counts, and a backend search() endpoint; frontend track only.
