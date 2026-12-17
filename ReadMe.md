# Vamshi Polishetti Portfolio

Personal portfolio website built with HTML, CSS, JavaScript, and Vite.

## Features

- Responsive portfolio layout
- Projects, skills, education, experience, and contact sections
- Contact form with server-side Gmail SMTP delivery and a themed email template

## Requirements

- Node.js
- npm
- Python 3.10 or newer for the contact API

## Environment Variables

Use [.env.example](.env.example) as a reference for your local `.env`. Set
`MAIL_PASSWORD` to a [Google App Password](https://support.google.com/accounts/answer/185833)
for the Gmail account in `MAIL_USERNAME`. Google requires 2-Step Verification
to create an App Password. Keep the credential in your local `.env` or in the
contact API host's secret settings. Remove the old
`VITE_FLASK_CONTACT_FORM_API_URL` and `VITE_API_KEY` settings.

The browser sends `name`, `email`, and `message` as JSON to `POST /send-email`.
The API delivers the message to `EMAIL_TO` and sets the visitor's email as
`Reply-To`, so you can reply directly from Gmail.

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

In a second terminal, start the contact API:

```powershell
python -m pip install -r requirements.txt
python -m flask --app contact_api run --port 5000
```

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

GitHub Pages serves the static frontend. Deploy `contact_api.py` separately
on a Python host with outbound STARTTLS access to `smtp.gmail.com:587`.
Use `pip install -r requirements.txt` to install dependencies and start the
single-process API with `waitress-serve --host=0.0.0.0 --port=$PORT contact_api:app`
on a Linux host that supplies `PORT`. Configure the server settings from
`.env.example` on that host, and set `CONTACT_ORIGINS` to the HTTPS origin of
your portfolio. The API limits the process to 20 delivery attempts per hour.

In GitHub repository settings under **Secrets and variables → Actions → Variables**,
set `VITE_CONTACT_API_URL` to the hosted API's HTTPS base URL. Redeploy the site
to pick up the setting.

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

## Contact Form Backend

The contact form expects the Flask API to support:

```text
POST /send-email
```

The frontend sends JSON with:

```json
{
  "name": "Sender Name",
  "email": "sender@example.com",
  "message": "Message text"
}
```

The request also includes the `X-API-Key` header from `VITE_API_KEY`.
