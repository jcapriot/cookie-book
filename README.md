# Cookie Book

Handwritten cookie recipes, transcribed, with a small tool for scaling batches, totaling ingredients, and switching units (cups, sticks of butter, grams, ounces).

- Open the site: https://jcapriot.github.io/cookie-book/
- `recipes.md` is the plain-text transcription.
- `src/recipes.py` holds the recipe data; `src/template.html` is the app. Run `python3 build.py` to regenerate `recipes.md`, `cookie-book.html`, and `index.html`.

Edits made in the app are saved in that browser only. Use Backup & export to keep a copy.

## Sending corrections

In the app, **Send corrections** opens a prefilled GitHub issue titled "Recipe corrections". When it is submitted, a workflow (`.github/workflows/corrections.yml`) merges the changes into `src/corrections.json`, rebuilds the site files, and opens a pull request. Merging the PR updates the site. `src/corrections.json` is layered over `src/recipes.py` by `build.py`.
