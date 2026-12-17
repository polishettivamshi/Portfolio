# Vamshi Polishetti Portfolio

Personal portfolio website built with HTML, CSS, JavaScript, and Vite.

## Features

- Responsive portfolio layout
- Projects, skills, education, experience, and contact sections
- Contact form connected to the existing Flask email API on Render

## Requirements

- Node.js
- npm

## Contact Form

The form sends `name`, `email`, and `message` as JSON to
`POST https://flask-contact-form-api.onrender.com/send-email`. The request
includes `VITE_API_KEY` in the `X-API-Key` header. The Render service handles
email delivery. The form clears the draft when the API returns HTTP success
and `{"success":true}`.

For local testing, copy [.env.example](.env.example) to `.env` if you do not
have one and set `VITE_API_KEY` to the value accepted by the existing API.
The URL defaults to the Render service and can be overridden with
`VITE_FLASK_CONTACT_FORM_API_URL`. Vite includes `VITE_` settings in the
browser bundle. Keep SMTP credentials on the Render service.

## Install

```bash
npm install
```

On Windows PowerShell, if `npm` is blocked by execution policy, use:

```bash
npm.cmd install
```

## Development

```bash
npm run dev
```

Windows PowerShell alternative:

```bash
npm.cmd run dev
```

Open the local URL printed by Vite, usually `http://localhost:3000/`.

## Production Build

```bash
npm run build
```

Windows PowerShell alternative:

```bash
npm.cmd run build
```

The production files are generated in:

```text
dist/
```

## GitHub Pages Deployment

This project can deploy through GitHub Actions.

Set `VITE_API_KEY` under **Settings ? Secrets and variables ? Actions**.
The deploy workflow accepts an Actions secret or repository variable with that
name. Set `VITE_FLASK_CONTACT_FORM_API_URL` there only if you need to override
the default Render URL. Rerun the Pages workflow after changing either value.

In GitHub, set Pages source to:

```text
GitHub Actions
```

## Preview Production Build

```bash
npm run preview
```

Windows PowerShell alternative:

```bash
npm.cmd run preview
```

## Favicons

`index.html` declares the site icons from the root of the deployed site, so the
files live in `public/` and Vite copies them to `dist/`:

| File | Purpose |
| --- | --- |
| `favicon.ico` | 16x16 / 32x32 / 48x48 multi-resolution icon |
| `favicon-48x48.png` | PNG icon declared in `<head>` |
| `favicon-96x96.png` | PNG icon declared in `<head>` |
| `favicon-192x192.png` | PNG icon declared in `<head>` |
| `favicon-512x512.png` | Large icon for platforms that request one |
| `apple-touch-icon.png` | 180x180 icon for iOS home screens |

Regenerate them after changing `public/images/Portfolio_icon.jpeg`:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/generate-favicons.ps1
```

`-Crop` accepts `WxH+X+Y` geometry and must be square. It defaults to
`170x170+67+14`, which frames the head and shoulders of the source photo; pass
`-Crop ""` to use the largest centred square instead. `-Source`, `-OutDir`,
`-IcoSizes`, `-PngSizes` and `-AppleTouchSize` can also be overridden.

Google only renders a favicon next to search results when the file is a square
(1:1) image that is at least 8x8px and preferably 48x48px or larger, and when
Googlebot-Image can crawl it. The favicon URL must also stay stable, because
Google caches favicons aggressively - a change can take several weeks to show up
in search results.

### SEO files

`public/robots.txt` and `public/sitemap.xml` are copied to the deployed site
root. Crawlers only honour `robots.txt` at the hostname root
(`https://polishettivamshi.github.io/robots.txt`), which a project Pages site
cannot control, but the sitemap is reachable at
`https://polishettivamshi.github.io/Portfolio/sitemap.xml` and can be submitted
in Google Search Console.

## Project Structure

```text
Portfolio/
  index.html
  style.css
  style.js
  contact.js
  admin/
  data/
  public/
    apple-touch-icon.png
    favicon.ico
    favicon-48x48.png
    favicon-96x96.png
    favicon-192x192.png
    favicon-512x512.png
    robots.txt
    sitemap.xml
    images/
  scripts/
    generate-favicons.ps1
  package.json
  .env
```
