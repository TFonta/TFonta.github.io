# Tomaso Fontanini

Personal academic website for Tomaso Fontanini, Assistant Professor at the University of Parma.

The site uses plain HTML and CSS. There are no dependencies, build steps, external fonts, or JavaScript requirements.

## Preview locally

From the repository directory, run:

```sh
python3 -m http.server 8000
```

Open <http://localhost:8000>. You can also open `index.html` directly in a browser.

## Publish on GitHub Pages

1. Push the site files to the repository's `main` branch.
2. In the GitHub repository, open **Settings → Pages**.
3. Under **Build and deployment**, select **Deploy from a branch**.
4. Choose **main** and **/ (root)**, then click **Save**.

GitHub will show the published URL on the Pages settings screen. For the current repository, `TFonta/tomaso.fontanini.github.io`, the default project URL is <https://tfonta.github.io/tomaso.fontanini.github.io/>. A repository named `tfonta.github.io` would instead publish at <https://tfonta.github.io/>.

All asset paths are relative, so the page works at either URL. The `.nojekyll` file lets GitHub serve the static files directly.

## Update content

- Edit `index.html` to change the biography, contact details, or publications.
- Publications are grouped by publication year. Add new entries at the top of the appropriate `publication-list`; copy an existing entry and update its title, authors, venue, and paper URL.
- Keep the note on HTR-MB: its journal issue is dated 2027, although it is already available online. SISMA appears under 2026, the publication year of the ICIAP 2025 workshop proceedings.
- Update the footer's “Last updated” date when editing the content.
- Edit `styles.css` to change the layout or colors.
- The portrait is `images/io_crop.png`.

## Content sources

Profile and contact information come from the [University of Parma profile](https://personale.unipr.it/ugovdocenti/person/199302). The page links to [Google Scholar](https://scholar.google.com/citations?user=29v-y4sAAAAJ&hl=en&sortby=pubdate) for the full publication list. Google Scholar could not be retrieved during implementation, so paper metadata was checked against university records, publisher records, and [DBLP](https://dblp.org/pid/194/5165.html), as available, on 2 December 2026.

| Paper | Record |
| --- | --- |
| HTR-MB | [Elsevier](https://www.sciencedirect.com/science/article/pii/S0031320326018224) |
| TECMO | [DBLP](https://dblp.org/rec/journals/tmm/ErgastiTBFFBP26), [coauthor's university bibliography](https://www.ce.unipr.it/people/bertozzi/pap/) |
| Divide and Align | [University repository](https://air.unipr.it/handle/11381/3073694) |
| Mechanochemical Johnson–Corey–Chaykovsky reaction | [Nature Communications](https://www.nature.com/articles/s41467-026-75499-3) |
| Revisiting Text-Guided Style Transfer Through Mamba | [DOI](https://doi.org/10.1109/ACCESS.2026.3692952) |
| SISMA | [University repository](https://air.unipr.it/handle/11381/3043553) |
| Mcgm-styler | [DOI](https://doi.org/10.1007/s00371-025-04226-8) |
| MARS | [DOI](https://doi.org/10.1145/3721482) |
| Mamba-ST | [DOI](https://doi.org/10.1109/WACV61041.2025.00757), [author preprint](https://arxiv.org/abs/2409.10385) |
| Semantic Image Synthesis via Class-Adaptive Cross-Attention | [DOI](https://doi.org/10.1109/ACCESS.2025.3529216) |
