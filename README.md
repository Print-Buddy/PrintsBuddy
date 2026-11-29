# PrintBuddy — Former MNIT Jaipur startup (closed)

A student-founded static website and original poster catalog. The earlier campus printing service was closed; the catalog and local size planner do not accept orders or payments.

## Build and verify

Requires Python 3.10+ and Node.js. From repository root:

```sh
python3 tools/build_catalog.py
python3 tools/check_site.py
python3 -m http.server 8080
````

Open http://localhost:8080/. The generated catalog includes 1,008 SVG variations, 12 collection pages, an index and updated SEO discovery files. Artwork uses original procedural templates, not 1,008 independently illustrated pieces. Legacy third-party image assets are excluded from the deployment artifact. Use only owned or properly licensed custom artwork.

GitHub Actions builds a scoped static artifact. Verify Pages source is GitHub Actions and confirm the public base URL before deployment; set PRINTBUDDY_BASE_URL when using a different domain. The default is https://print-buddy.github.io/PrintsBuddy/.

## Admin

Firebase admin custom claim (admin: true) is required. Configure the claim through a trusted Firebase Admin SDK environment; never through browser JavaScript. Backend authorization and rules must be reviewed separately. Live authentication, provider configuration and analytics are not verified here. The new home page does not load the previous analytics tracking script; verification files remain.

The December 4, 2026 degree-day visit is not a promise of printing availability, prices, delivery or payment processing.

## Gallery and arcade V3

Install Pillow (`python3 -m pip install Pillow==11.3.0`) and run `python3 tools/build_gallery.py` after the catalog build. Archive previews are reduced-resolution references, not a license to reproduce or sell artwork. Missing and duplicated source previews are explicitly marked. Museum artwork is loaded on request from the Art Institute of Chicago public-domain API; its availability is external. The new arena has four original 2D canvas games including pseudo-3D rally rendering, fixed-step physics and local best scores. Offline caching covers only the public arena assets after a successful first load; admin pages are never cached.
