# Tomaso Fontanini

Personal academic website for Tomaso Fontanini, Assistant Professor at the University of Parma.

The site uses plain HTML and CSS, with a small inline script for the theme toggle in the top-right corner. It follows the visitor's system theme until they choose light or dark mode, then remembers that choice in their browser. The content remains accessible without JavaScript. A Python script updates the publications from Google Scholar; it uses only the Python standard library, with no packages or API keys to install.

## Preview locally

From the repository directory, run:

```sh
python3 -m http.server 8000
```

Open <http://localhost:8000>. You can also open `index.html` directly in a browser. The saved publications are already part of the HTML, so previewing doesn't require fetching Scholar.

## Publish and enable automatic updates

1. Push these files to the repository's `main` branch.
2. In **Settings → Pages → Build and deployment**, select **GitHub Actions** as the source.
3. In **Actions**, enable workflows if prompted. Open **Update publications and deploy site** and select **Run workflow** for the first deployment, or push a change to `main`.

The workflow refreshes publications every Monday at 06:17 UTC, on pushes to `main`, and when run manually. It commits updated publication data and HTML to `main`, then deploys the static site to GitHub Pages in the same run. No personal access token or Scholar credentials are needed. Repository rules must permit the workflow's `GITHUB_TOKEN` to write the generated files to `main`; if your organization restricts write tokens or the branch requires pull requests, adjust that policy for the updater before enabling it.

The default published URL for this repository is <https://tfonta.github.io/>. All asset paths are relative, so the page also works under a project subdirectory.

## Publications

[`scripts/update_publications.py`](scripts/update_publications.py) reads the public [Google Scholar profile](https://scholar.google.com/citations?user=29v-y4sAAAAJ&hl=en&sortby=pubdate). It fetches up to 100 profile entries, orders them by year while retaining Scholar's order within each year, and saves the latest ten to `data/publications.json`. Titles link to the corresponding Scholar records. Author lists, venues, publication years, and preprints follow Scholar's metadata, including any abbreviated author lists.

The script regenerates only the marked publications region in `index.html`, retaining the existing layout and highlighting Tomaso Fontanini's name. **Edit your Scholar profile to correct publication metadata; no manual HTML entries are needed.** The page displays the last successful sync date separately from the footer's content update date.

Google Scholar can block automated requests or change its HTML. The scheduled job uses `--allow-stale`: if a request fails or returns no valid publications, it emits a workflow warning and deploys the last saved list without changing its sync date. A failed refresh never intentionally clears the publications. Check the Actions log if the sync date stops advancing.

To fetch and update locally (Python 3.11 or newer):

```sh
python3 scripts/update_publications.py
```

To change the number of papers, add `--limit 15` (1–100) to the refresh command in `.github/workflows/publications.yml`. To regenerate the HTML from saved data without making a network request:

```sh
python3 scripts/update_publications.py --offline
```

Run the importer's tests with:

```sh
python3 -m unittest discover -s tests -v
```

## Update other content

- Edit `index.html` to change the biography or contact details, outside the generated publication markers.
- Update the footer's “Last updated” date when editing that content.
- Edit `styles.css` to change the layout or colors.
- The portrait is `images/io_crop.png`.
- The IMPLab affiliation logo is `images/implab_lightcolor.png`.
- The Cat navigation tab links to Klathu's photo section, using `images/klathu.jpeg`.

Profile and contact information come from the [University of Parma profile](https://personale.unipr.it/ugovdocenti/person/199302).
