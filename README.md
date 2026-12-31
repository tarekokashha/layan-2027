# Hôtel Minuit · Suite 2027

A private, single-page New Year 2027 interactive web experience for **Layan (`ليان` / `Lily`)**.

No build step, no runtime dependencies, no backend, no visitor tracking (`noindex`). The only external requests are Google Fonts.

## Editing names, playlist link, or the letter

Everything customizable lives in the `CONFIG` object near the top of `<script>` in `index.html`:

- `NAME_AR`: `"ليان"`
- `NAME_EN`: `"Layan"`
- `NICKNAME`: `"Lily"`
- `FROM`: `"Tarek"`
- `YEAR`: `2027`
- `PLAYLIST_TITLE`: title shown on the Suite 2027 vinyl playlist card
- `PLAYLIST_URL`: optional Spotify / YouTube / Apple Music URL (when filled in, turns the playlist card into a live clickable button)
- `LETTER_PARAGRAPHS`: array of paragraphs inside the wax-sealed letter

## Deploy to Vercel

1. Go to https://vercel.com/new and import this private repository (`tarekokashha/layan-2027`).
2. Framework Preset: **Other**. Leave Build Command and Output Directory empty.
3. Click **Deploy** (`.vercelignore` ensures only static site files ship).

## Local automated tests

```bash
python3 -m unittest tests/test_midnight_suite.py -v
```
