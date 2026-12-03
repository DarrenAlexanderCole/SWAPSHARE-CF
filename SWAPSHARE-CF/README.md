# SWAP website (swapshare)

The SWAP website, rebuilt from the WordPress.com site (swapshare6.wordpress.com) as a fast static site for Cloudflare.

## Deploy on Cloudflare
Workers & Pages → Create → Import a repository → pick this repo.
- Root directory: `SWAPSHARE-CF`
- Build command: *(leave empty)*
- Deploy command: `npx wrangler deploy` (the default)
- `wrangler.jsonc` tells Cloudflare to serve the `public/` folder.

Every push to `main` redeploys automatically.

## Editing
- Page text lives in `tools/build.py`; team and partner bios live in `data/team.json` and `data/partners.json`.
- After editing, run `python3 tools/build.py` and commit the updated `public/` folder.
- Styles: `public/assets/site.css`. Motion and interactions: `public/assets/site.js`.

## Media
Images, PDFs and looping videos are self-hosted in `public/media/` (same `2026/10`, `2026/11` folders as WordPress).
`tools/optimize_media.py` resizes originals from a WordPress media export and writes `data/media-manifest.json`.
