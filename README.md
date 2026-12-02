# sailelevier.com

Source for **https://www.sailelevier.com**, the portfolio of the Mexican visual artist Sai Lelevier, with
Academia de Arte Lelevier (workshops) and Galería Lelevier. Bilingual: Spanish and English.

The site is plain static HTML/CSS/JS hosted on **Wix (Editorless / Headless static hosting)**, site ID
`557db54e-568d-416b-a224-f227f8bde71e`. Images live in the site's Wix Media Manager and are served,
resized and converted to WebP/AVIF, by Wix's image CDN (`static.wixstatic.com/.../v1/fit/...`).

## Layout

| Path | What it is |
| --- | --- |
| `site/` | **The deployed site, exactly as live.** Edit here and upload these files to Wix. |
| `src/` | Unminified sources (`lelevier.css`, `lelevier.js`, `idioma-lelevier.js`) and `build.py`, the generator used for the redesign. |
| `original/` | The site as it was before the redesign (Nov 2026), kept for reference and rollback. |
| `tools/` | Playwright scripts used to test and screenshot the site. |

### Pages

| Spanish | English | Content |
| --- | --- | --- |
| `index.html` | `en.html` | Hero, the three areas, selected paintings with lightbox, series, biography, contact |
| `academia.html` | `workshops.html` | Lelevier Art Academy: archive of 76 classes and workshops, with filters and search |
| `galeria.html` | `gallery.html` | Lelevier Gallery: works by guest artists, address and contact |

Shared assets: `lelevier.css` (design system, dark theme), `lelevier.js` (page transitions, scroll
reveals, header, lightbox, carousels, catalog filters), `idioma-lelevier.js` (remembers the language
choice and suggests the other language; it never redirects, so search engines index both).

## Editing

- **Small change** (text, a new painting, a new workshop): edit the file in `site/` directly.
- **Shared CSS or JS:** edit `src/`, then minify into `site/`:

  ```bash
  npx terser@5.36.0 src/lelevier.js -c -m --format ascii_only=true -o site/lelevier.js
  npx csso-cli@4.0.2 src/lelevier.css -o site/lelevier.css
  ```

  Bump the `?v=` query on the `lelevier.css`/`lelevier.js` links in every page so browsers fetch the new files.
- **New images:** upload them to the site's Wix Media Manager and reference them through the CDN, for example
  `https://static.wixstatic.com/media/<id>~mv2.jpg/v1/fit/w_900,h_900,q_82,enc_auto/<id>.webp`.

`src/build.py` regenerates the six pages from `original/` into `build-out/`. Its output matches
`site/` except for the SEO structured data (JSON-LD) that was added to `site/` afterwards, so treat
`site/` as the source of truth.

## Deploying to Wix

Upload the changed files from `site/` to the Wix site, keeping their paths. Uploading only the
changed files keeps the rest of the site as it is. Ways to do it:

- Ask Claude with the Wix connector to upload them (it uses Wix's `UploadHeadlessWebsiteFiles` / file patch helpers).
- Or the Wix drop API, as in Wix's "Upload a Website or HTML Files" guide.

Wix inserts its own `wix-site-script` tag when serving pages; it is not part of these files.

## SEO

- `sitemap-lelevier.xml` lists all six pages with their Spanish/English alternates and the artwork images.
  It is referenced from the site's `robots.txt` (edited in Wix: SEO Tools → Robots.txt Editor)
  next to Wix's own `sitemap.xml`.
- Every page has a unique title and description, canonical and hreflang links, Open Graph tags and
  JSON-LD (artist, artworks, gallery, academy).
- The site's `llms.txt` (managed in Wix) describes the artist, pages and contacts for AI search tools.

### Google Search Console

The site is verified in Google Search Console through the `google-site-verification` meta tag in
`site/index.html`. Keep that tag: Google rechecks it, and removing it loses ownership.
