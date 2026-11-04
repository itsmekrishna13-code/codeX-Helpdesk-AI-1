# Branding: anonymous vs college version

The project plan says the real college name must not appear anywhere the hackathon judges evaluate
(UI, GitHub, PPT, video). The UI therefore has two modes, chosen at build time:

| `NEXT_PUBLIC_BRAND` | What you get |
|---|---|
| `sample` (default) | Anonymous "Sample University" interface |
| `college` | Website-style interface with the real college name, menus and links |

## Use the college version
1. In `.env.local`: `NEXT_PUBLIC_BRAND=college`
2. Restart `npm run dev`.

## Submitting anonymously (hackathon evaluation)
- Keep `NEXT_PUBLIC_BRAND=sample` on the deployed site you submit.
- **Delete both `brand-college/` and `public/brand-college/`** (text content and the college images/logo) before pushing to the public repo. The images show the real name, and files in `public/` are served even when the sample brand is on. The build keeps working without it: `next.config.js` swaps in `brand-college-stub.ts`.
- Run `npm run check:anon:submit`. It must print "Anonymity check passed." (it fails if the folder still exists).
- The normal `npm run check:anon` skips `brand-college/` so local work is not blocked.

## Still needed for the college version
- Colours are sampled from the college banners (royal blue, gold, crimson) in `styles/globals.css`; the emblem is cropped from a banner at `public/brand-college/logo.png` (replace with a higher-resolution file if you have one).
- Confirmation from the organisers/college that showing the real name is allowed for the stage you are submitting.
