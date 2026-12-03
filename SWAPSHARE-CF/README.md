# SWAP website (swapshare)

The SWAP website, rebuilt from the WordPress.com site (swapshare6.wordpress.com) as a fast static site for Cloudflare.

## Deploy on Cloudflare
Workers & Pages → Create → Import a repository → pick this repo.
- Build command: *(leave empty)*
- Deploy command: `npx wrangler deploy` (the default)
- `wrangler.jsonc` tells Cloudflare to serve the `public/` folder.

Every push to `main` redeploys automatically.

## Editing
- Page text lives in `tools/build.py`; team and partner bios live in `data/team.json` and `data/partners.json`.
- After editing, run `python3 tools/build.py` and commit the updated `public/` folder.
- Styles: `public/assets/site.css`. Motion and interactions: `public/assets/site.js`.

## Media
Images, GIFs and PDFs currently load from the WordPress.com media library.
To self-host them, put the files in `public/media/` (keeping the `2026/10`, `2026/11` folders),
set `MEDIA = "/media"` in `tools/build.py`, and rebuild.
