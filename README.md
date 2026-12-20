# Idera Moses-Oke portfolio

Live site: https://idera-oncontent.netlify.app

## How this works

This repository holds every file of the site. When anything here changes, Netlify notices,
rebuilds the page in about 30 seconds and puts it live. There is nothing to upload.

## Where to change things

All the words live in the `content` folder. You never need to touch the other files to edit text.

| To change... | Open this file | What to edit |
|---|---|---|
| Headline, intro, email, LinkedIn, location | `content/site.json` | `headline`, `intro`, `email`, `linkedin`, `location` |
| The three numbers under your intro | `content/site.json` | `stats` |
| The stats floating around your photo (up to 7) | `content/site.json` | `photo_stats` (colour: pink, green, blue or white) |
| A sample's title, description, link or section | `content/samples.json` | find the sample by its `title` |
| A section's name or one-line intro | `content/samples.json` | `sections` at the top |
| The brand logo strip | `content/brands.json` | add, remove or reorder entries |

### Editing on GitHub

1. Open the file, for example `content/samples.json`.
2. Click the pencil icon ("Edit this file").
3. Change only the text inside the quotation marks.
4. Click **Commit changes**, then **Commit changes** again.
5. Wait about 30 seconds and refresh the live site.

### Three rules that keep the files working

- Keep the quotation marks around every piece of text: `"title": "My new title"`.
- Keep the commas between entries. Every line inside `{ }` ends in a comma, except the last one.
- To use a quotation mark inside text, put a backslash before it: `"She said \"hello\""`.

If a change breaks something, Netlify keeps the last working version live and shows the error on its
Deploys page. Every change is saved in GitHub's history, so any edit can be undone.

## What each sample field means

- `sec`: which section it sits in (`youtube`, `blog`, `copy`, `travel`, `health`, `history`, `email`)
- `kind`: `video` (YouTube), `live` (published article) or `pdf` (a document in `public/samples`)
- `outlet`: the brand or channel name shown on the card
- `url`: the live link; `yt`: the YouTube video ID; `pdf`: the file in `public/samples`
- `img`: a photo in `public/img` for the card; without one, the card gets a drawn cover
- `art`: the on-page article in `public/articles` (the file name without `.html`)
- `stat`: a small label on the card image, like `945K views`
- `spec`: `true` marks a spec piece

## Folders

- `content/`: the words (edit these)
- `public/`: images, PDFs and article copies that go online as they are
- `template.html`: the page design
- `build.py`: joins the words and the design into the page (Netlify runs it for you)
