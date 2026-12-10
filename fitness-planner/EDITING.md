# Editing the Willness Fit Planner

The PDFs are generated from code, so you can change text, colours and layout and rebuild them in seconds.

## Files
- `build_fitness.py` makes the three printable PDFs (vegetarian, vegan, meat lovers).
- `build_html.py` makes the browser planners (`.html`), which the member app also uses.
- `assets/willness-logo.png` is the logo on every page.

## Common edits
- **Edition colours and names:** the `EDITIONS` dictionary at the top of `build_fitness.py` (`main` is the strong colour, `tint` the light one).
- **Monthly and weekly quotes:** `MONTH_QUOTES` and `WEEK_QUOTES`.
- **Seasons:** `SEASONS`.
- **Recipes:** `RECIPES[diet][season]`. Each `R(...)` call has name, kcal, protein, carbs, fat, ingredients and method.
- **Fonts:** `Display` (DejaVu Sans Bold) for headings, `Serif` and `Body` for text. Change the file names in the font list.

## Rebuild
```bash
cd fitness-planner
python3 build_fitness.py   # PDFs
python3 build_html.py      # browser planners
```
Then add the cover pages and copy the PDFs into `../pdfs/` so the member app serves the new versions:
```bash
python3 apply_covers.py   # puts assets/covers/*.pdf on page 1 of each planner
```
Covers live in `assets/covers/`. To change a cover, replace that file and rerun `apply_covers.py`.

## Notes
- Tick and cross boxes and text fields are PDF form fields. They keep working after you rebuild.
- Calories and macros are estimates. Check them before you publish changes to recipes.

## EPUB versions
```bash
cd fitness-planner
python3 build_epub.py   # writes one fixed-layout EPUB per edition into epub/
```
The EPUBs are fixed-layout, so each page looks like the PDF page. They are build outputs and are not committed to git.
