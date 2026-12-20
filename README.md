# Tech News

Personal mobile-first technology headline reader. Dark by default, muted plum and sage, no analytics or advertising. Bookmarks and read status live in browser local storage.

## Deployment
In GitHub repository Settings → Pages, set Build and deployment Source to GitHub Actions. Then open Actions → Refresh news and deploy → Run workflow. The expected site URL is https://jadesthedev.github.io/tech-news/ . A successful run is required before the site is considered live.

The workflow refreshes every two hours (GitHub schedules can be delayed), and publishes the docs directory. It uses public publisher RSS/Atom endpoints, no API keys. The refresh button reloads published JSON; it does not trigger a server refresh.

## Local development
Use Python 3.12, run `pip install -r requirements.txt`, then `python backend/aggregate.py`. Serve with `python -m http.server 8000 --directory docs` and visit http://localhost:8000.

## Sources
Initial candidates: Ars Technica, MIT Technology Review, IEEE Spectrum, The Verge, OpenAI, Google DeepMind, Hugging Face, NVIDIA. These publisher-hosted URLs have been identified from feed documentation/directories but live parsing still needs to be verified via the workflow. Failed sources are shown in the interface and existing headlines retained. Only headlines, dates, source labels and links are republished. Review publisher terms before expanding public distribution.

Next: verified dedicated sustainability/security/developer sources, additional publishers where official feeds or APIs exist, native Kotlin Android client consuming docs/data/news.json, notifications. No private data belongs in this public repository.

## Data
JSON schema: updated_at, sources (status list), articles (id, title, url, source, category, published). Undated articles remain undated. Duplicate canonical URLs and exact normalized headlines are removed; related stories from different outlets can remain.
