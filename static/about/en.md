# In short

**repo2social** helps you show projects on social networks, for example a GitHub project, a website, a concert or your own photos and videos.

It takes readable screenshots, can put text on images, builds vertical short videos, drafts the post texts and publishes everything to the platforms you choose. Where there is no API (e.g. Twitch Stories or Xing), you get a ready-made package to upload by hand.

The app runs **on your own computer**. There is no server, no account with us, no ads and no tracking. The source code is free (MIT license): you may use, change and share it. Please credit the author **schelter87**.

> Version {{VERSION}} · License MIT · Documentation CC BY 4.0 · © 2026 schelter87

# FAQ

### Does repo2social cost anything?
No. It is free and open source. Costs can only come from individual platforms: X (Twitter) charges for every post made through its API, and posts with a link cost noticeably more. All other built-in platforms work with a normal free account.

### Is there a version without installing?
Yes: **repo2social Lite** at [https://schelter87.github.io/repo2social/lite/](https://schelter87.github.io/repo2social/lite/). It is a single HTML page that runs entirely in your browser (interface in German). It reads GitHub projects, previews websites, takes screenshots via screen sharing, creates cards and images with text, writes texts for 20 platforms and posts directly to Mastodon, Bluesky, Misskey and Lemmy. Automatic screenshots with readability check, short videos and the other platform integrations are only in this full version. See **Documentation → Lite version**.

### Do I need a GitHub account?
No. In step 1 choose "Something else (without GitHub)". Enter a title, a description and optionally a link, then upload your own photos, videos or a website. A GitHub token is only needed if you search many repositories (GitHub otherwise allows only 60 requests per hour) or want to host images for Threads/Instagram on GitHub.

### Where is my data stored?
On your computer. Credentials are in `config.json`, projects, screenshots and uploads in the `data` folder. Display settings are stored in your browser. Data only leaves your computer when you trigger an action that needs it. Details are in **Privacy**.

### What does "easy to read" mean for screenshots?
repo2social measures the real font size on the captured page and calculates how big it appears on a phone when the image is shown at full width. From about 11 pixels text counts as easy to read, between 8.5 and 11 as borderline, below that as too small. The contrast between text and background is also checked against WCAG.

### Why are desktop screenshots often "too small"?
A desktop screen is about four times as wide as a phone. When the whole screen is shrunk to phone size, the text shrinks too. That is why repo2social also creates **enlarged crops** around the main heading and phone-sized screenshots.

### Can I post Twitch Stories?
Twitch offers no API for that; stories can only be posted in the Twitch app. repo2social creates a matching vertical video in the **Studio** (9:16, up to 60 seconds) and a download package. In step 7 select Twitch Story under "Upload by hand".

### How do I put text on an image or video?
In step 5 (**Studio**): click "Use current selection", write a text per slide and choose position, font, colours and format. Then "Create images with text" or "Create short video". The preview shows the result immediately.

### Can I download the finished posts?
Yes. Every tile has a **⬇** button. Step 7 has "Download everything as ZIP": all selected images and videos, their descriptions and the texts for every platform.

### Why is my TikTok video private or a draft in the app?
TikTok only allows public posts through its API after the app has been audited by TikTok; unaudited apps can only post privately. repo2social therefore sends the video as a **draft to your TikTok inbox**, and you publish it there yourself. Alternatively use "TikTok (by hand)" with a download package.

### Why is there no Xing integration?
Xing offers no API for posting to personal profiles. repo2social prepares a package with image and text and opens xing.com so you can share it in a few seconds.

### Why are links on Instagram not clickable?
That is an Instagram rule: links in regular posts are never clickable, and the story link sticker cannot be set through the API. That is why the short link is printed large on the graphic, with a "link in bio" note.

### How does PeerTube work?
PeerTube is a free, decentralised video platform in the Fediverse – like YouTube without ads or a central owner. You need an account on a PeerTube instance (list at joinpeertube.org). repo2social uploads your video to your channel: the **first line** of the text becomes the title, the rest the description, **#hashtags** become tags (max. 5). A selected image becomes the **thumbnail**. Under 🔑 Accounts you choose channel, privacy (public, unlisted, private) and a license such as CC-BY. Large videos are uploaded in chunks. PeerTube then transcodes the video, which can take a few minutes.

### Do I need FFmpeg?
Only for videos (conversion, Studio videos, thumbnails). Screenshots, images and texts work without it. Install it on Windows with `winget install ffmpeg`, on macOS with `brew install ffmpeg`, on Linux with your package manager.

### Can I use the app without a mouse?
Yes. All buttons, fields, tabs, images and the colour picker are keyboard accessible. **⚙️ Display** lists all shortcuts. Screen readers get announcements, for example when screenshots are done.

### May I change and redistribute repo2social?
Yes, explicitly. The MIT license allows everything, including commercial use. The only condition: keep the notice "Copyright (c) 2026 schelter87" and the license text. See **Sharing & forking**.

### I found a bug. What now?
Click **💬 Feedback** at the top. You can open it as a GitHub issue, send it by email or copy the text. Nothing is sent automatically.

### Is this legally fine?
You are responsible for your content. Only capture pages you are allowed to show, only use music, images and videos you have the rights to, and ask people before publishing photos of them. This is not legal advice.

# Documentation

## Lite version (in the browser, no installation)
Address: [https://schelter87.github.io/repo2social/lite/](https://schelter87.github.io/repo2social/lite/); file: `docs/lite/index.html`. Six steps: source (GitHub or without GitHub) · preview at desktop/tablet/phone width and screenshot · project card, own photos and videos with alt text · studio (text on image) · texts per platform · publish or download as ZIP.

- **Screenshots** are not automatic: "📸 Bildschirmfoto" captures one frame of the preview via your browser's screen sharing (choose **this tab**; desktop Chrome, Edge, Firefox). Pages that forbid framing (e.g. github.com) must be opened in a new tab.
- **Direct posting** to Mastodon, Bluesky, Misskey and Lemmy, if the instance allows cross-origin requests (CORS). Other platforms get a share window or copyable text.
- **Not included:** short videos and stories, readability check, link shortener, AI texts, image hosting, saved projects.
- **Privacy:** no server. Requests only go to GitHub, the previewed page and the platforms you post to. Credentials are sent only to the platform and forgotten when you close the tab unless you tick "merken" (remember) – only do that on your own device.

## Installation
1. Install **Python 3.10 or newer** (python.org).
2. For videos also install **FFmpeg**.
3. Unpack the folder and start: Windows: double-click `start.bat`. macOS/Linux: `./start.sh`.
4. The first start sets everything up (1–2 minutes). Then your browser opens `http://localhost:8787`.

The app is only reachable from your own computer. To stop it, press `Ctrl` + `C` in the console window.

## The 7 steps
1. **What do you want to share?** A GitHub project or something else.
2. **Screenshots** are created automatically.
3. **Choose images:** filter by readability, device or language.
4. **Your own photos & videos:** add them, set the order, write image descriptions.
5. **Studio:** text on images, short videos (optional).
6. **Link & texts:** short link and one text per platform, from a template or with AI.
7. **Publish & download:** post automatically, packages for platforms without an API, ZIP download.

## Sources for GitHub projects
Tabs let you choose what to capture: the **GitHub page** (repository page with README, releases, GitHub Pages site, homepage), **index.html** files (live or rendered from the repository), a **sitemap.xml** (tick the pages you want; repo2social finds the matching file), a **folder** browser, or **any address**. For a user name, all public repositories are listed.

## Posts without GitHub
Choose "Something else (without GitHub)", fill in title, description, link and hashtags. Optionally capture a public address or upload your own website as a **ZIP**, **HTML files** or a **whole folder**. It stays on your computer. Add photos and videos in step 4.

## Language and readability
Each page's language is detected (German, English, French, Spanish, Dutch, Italian). Pages that translate themselves based on the browser language are captured in **both languages**. Every page is captured at desktop, tablet and phone size, plus a 4:5 phone crop and enlarged desktop/tablet crops.

## Ready-made graphics
Each project gets three graphics: **post 4:5**, **story 9:16** and **landscape 16:9** with title, description, tags, short link and a screenshot. Pick the screenshot with "☆ for graphic".

## Studio
- **Formats:** 9:16 (Reels, TikTok, Shorts, Twitch and Instagram Stories), 4:5, 1:1, 16:9.
- **Fit:** whole image on a blurred background, or crop to fill.
- **Text style:** font (including Atkinson Hyperlegible, Lexend, OpenDyslexic), size, colour, box colour and opacity, alignment, bold. Contrast is checked.
- **Per slide:** text, position (top, middle, bottom), duration.
- **Video:** subtle zoom on images, keep original sound, your own music with volume, closing card with link.
- Twitch and Instagram Stories are limited to 60 seconds; the Studio warns you.

## Platforms with automatic posting

| Platform | Type | What you need |
|---|---|---|
| Mastodon (also GoToSocial, Akkoma) | Fediverse, open source | instance URL + token |
| Bluesky | open protocol | handle + app password |
| Lemmy | Fediverse forums | instance, user, password, communities |
| PeerTube | Fediverse video | instance, user, password, optional channel, privacy, license |
| Pixelfed | Fediverse photos | instance URL + token |
| Misskey / Sharkey | Fediverse | instance URL + token |
| Threads | Meta | Meta app, token, public image hosting |
| Instagram | Meta | business/creator account, Meta app, image hosting |
| LinkedIn | Microsoft | LinkedIn app with "Share on LinkedIn", connect with one click |
| TikTok | ByteDance | TikTok app with upload permission; the video becomes a draft in the app |
| Telegram | channel/group | bot token, bot as admin |
| Discord | server channel | webhook URL |
| X (Twitter) | paid | developer account with credits |

## Platforms "by hand"
For platforms without a (free) API, repo2social builds a **package**: matching media, text to copy and instructions, and it opens the upload page. Included: Twitch Story, TikTok (by hand), YouTube Shorts, Xing, LinkedIn (by hand), Facebook, Reddit, WhatsApp, Pinterest.

## Accounts (🔑 Accounts)
Every platform has its own section with explanations and a "Test connection" button. For **LinkedIn** and **TikTok** enter the client ID and secret of your own developer app and click "Connect". Redirect URLs: `http://localhost:8787/oauth/linkedin/callback` and `http://localhost:8787/oauth/tiktok/callback`.

## Image hosting for Threads and Instagram
Meta downloads media from a public address. **github** mode uploads files to a branch of a **public** repository; they stay public permanently, including in git history. **self** mode shares files through a tunnel (e.g. `cloudflared tunnel --url http://localhost:8787`); only the shared files are reachable, never the interface or credentials.

## Short links, texts and AI
Short links: Shlink → YOURLS → Bitly → is.gd → TinyURL → original link. Lemmy always uses the full link. Texts come from templates (German, English or both) with character counters. Optional AI: **Ollama** (local) or **Claude** (cloud). For Lemmy and Reddit the first line is the title.

## Download and export
⬇ on each tile downloads a single file. "Everything as ZIP" contains a `medien` folder (in your order, with descriptions), a `texte` folder (one text per platform) and a `LIESMICH.txt` with tips. Platforms "by hand" get their own package.

## Display and accessibility (⚙️ Display)
Light, dark or system; eight colour schemes including high contrast; custom colours with a colour picker (colour field, hue slider, HEX/RGB/HSL input, eyedropper) and a live contrast check; accessible fonts; font size, line, letter and word spacing; border width, style and radius; large focus outline; large click targets; underlined links; animations off; zoom from 50 to 300 percent.

## Keyboard

| Key | Action |
|---|---|
| `Tab` / `Shift` + `Tab` | next / previous element |
| `Enter` / `Space` | press button, toggle checkbox |
| `←` `→` | switch tabs, move sliders |
| `Esc` | close dialog |
| `Alt` + `Shift` + `A` | display settings |
| `Alt` + `Shift` + `D` | light / dark |
| `Alt` + `Shift` + `+` / `−` / `0` | zoom |
| `Alt` + `Shift` + `1` … `7` | jump to step 1–7 |

## Troubleshooting
- **"GitHub limit reached":** add a GitHub token under 🔑 Accounts.
- **Video buttons disabled:** FFmpeg is missing.
- **Threads/Instagram cannot load the image:** the image hosting is not publicly reachable.
- **Lemmy login fails:** with two-factor authentication API login is not possible; use a separate account.
- **LinkedIn/TikTok "redirect_uri" error:** the redirect URL in your developer app must match exactly.

## More platforms (ideas)
Free platforms with an API that are not built in yet: **Nostr**, **Tumblr**, **dev.to** and **Hashnode**, **Matrix** rooms, **Slack**/**Mattermost** webhooks, **Friendica**. YouTube, Facebook Pages, Pinterest and Reddit have APIs, but with provider review or restrictions.

# Privacy

## Principle
repo2social only runs on your computer. There is no server of ours, no sign-up, no analytics, no tracking and no ads. Fonts and code are local; no external fonts or CDNs are loaded. The interface is only reachable at `localhost`.

## Stored on your computer
- **`config.json`:** your credentials, in plain text (on Linux/macOS readable only by you). Never share or upload this file.
- **`data` folder:** projects, screenshots, graphics, your uploaded photos, videos, music and websites.
- **Your browser:** display settings, selection, Studio drafts, active platforms.

**Deleting:** single projects under 🗂 Projects, everything at once with "Delete all data". Remove credentials by deleting `config.json`; browser settings via the site data for `localhost`.

## What leaves your computer, and when

| Action | What is sent | To whom |
|---|---|---|
| Search GitHub | user/repo name, your token if set | GitHub |
| Capture a page | a normal page visit (your IP is visible) | the site operator |
| Shorten a link | the long link | your Shlink/YOURLS or Bitly, is.gd, TinyURL |
| AI texts (optional) | project info and README excerpt | Ollama (local) or Anthropic (cloud) |
| Publish | texts, images, videos, descriptions | only the platforms you selected |
| Image hosting for Threads/Instagram | images and videos | public GitHub repo or tunnel provider |
| Feedback | only what you send yourself | GitHub (public) or email |

Cookie banners are only **hidden** during capture, never accepted.

## Important
- **Published means public.** The rules and privacy policies of each platform apply.
- **GitHub image hosting is permanently public**, including git history.
- **Third-party rights:** ask people before publishing their photos; only use material you have rights to.
- **Link shorteners** may count clicks. Use Shlink or YOURLS on your own server if you don't want that.

# Tools & licenses

| Component | Purpose | License |
|---|---|---|
| Python | language | PSF License |
| FastAPI | server API | MIT |
| Uvicorn | web server | BSD-3-Clause |
| Requests, python-multipart | HTTP, uploads | Apache-2.0 |
| requests-oauthlib | X sign-in | ISC |
| Playwright + Chromium | screenshots, text layers | Apache-2.0 / BSD-3-Clause |
| Pillow | images | MIT-CMU |
| FFmpeg (optional) | video | LGPL-2.1+ / GPL-2+ (depending on build) |
| Atkinson Hyperlegible | font | SIL OFL 1.1 (© Braille Institute) |
| Lexend | font | SIL OFL 1.1 (© Lexend Project Authors) |
| OpenDyslexic | font | SIL OFL 1.1 (© Abbie Gonzalez, Reserved Font Name) |
| Ollama (optional) | local AI | MIT |
| Shlink, YOURLS (optional) | own link shortener | MIT |
| cloudflared (optional) | tunnel | Apache-2.0 |

Font license files are in `static/fonts`. Open-source platforms: Mastodon, Pixelfed, Lemmy, Misskey, PeerTube (AGPL-3.0); Bluesky (AT Protocol, reference software MIT/Apache-2.0). Similar self-hosted projects: **Postiz** (AGPL-3.0) and **Mixpost** (Lite edition MIT).

# Sharing & forking

repo2social is licensed under the **MIT license**, © 2026 **schelter87** (github.com/schelter87): you may use, copy, modify, merge, publish, sell and develop it further, also in your own projects. **Condition:** keep the notice "Copyright (c) 2026 schelter87" and the license text from `LICENSE` in every copy and fork. There is no warranty.

This help and the documentation are **CC BY 4.0** – free to use and adapt with attribution to "schelter87".

**Exception:** the bundled fonts are under the SIL Open Font License. If you redistribute the font files, include their license files from `static/fonts`.

**Explicitly welcome:** fork it, add platforms, translate it, make it better, no need to ask. A short note such as "Based on repo2social by @schelter87" in your README is appreciated. And if you like, tell us via Feedback.

# Feedback

Click **💬 Feedback** at the top. Choose the type (bug, idea, accessibility, question, praise), write a title and description, then decide: **Report on GitHub** (opens a pre-filled public issue), **Email** (if an address is configured) or **Copy text**. Technical info (version, browser, screen size, active platforms) is only attached if you tick the box; credentials and content are never attached. You see a preview first. If you run a fork, set your own repository and email under 🔑 Accounts → Feedback channel.

# Versions

## {{VERSION}}
- **repo2social Lite:** new version without installation, right in the browser (a single HTML file on GitHub Pages)

## 0.5.1
- **License:** now MIT with attribution (© 2026 schelter87) instead of MIT-0; documentation CC BY 4.0 instead of CC0

## 0.5.0
- **PeerTube:** upload videos to your channel with title, description, tags, thumbnail, privacy and license; large files in chunks

## 0.4
- Posts **without GitHub**: your own photos, videos, websites (ZIP, files, folder)
- **Studio:** text on images, short videos 9:16/4:5/1:1/16:9 with music and closing card
- New platforms: **Lemmy**, **Misskey**, **LinkedIn**, **TikTok** (draft to the app)
- Packages for platforms without an API: Twitch Story, Xing, YouTube Shorts, Facebook, Reddit, WhatsApp, Pinterest
- Single-file download and ZIP export
- Searchable help with FAQ, documentation, privacy and licenses in German, plain German and English
- Feedback channel, MIT-0 license

## 0.3
- Source selection: GitHub page, index.html, sitemap.xml, folder, address
- Display & accessibility: colour schemes, colour picker, fonts, borders, zoom, keyboard

## 0.2
- Web interface, readability check, Mastodon, Bluesky, Threads, Instagram, Pixelfed, Telegram, Discord, X
