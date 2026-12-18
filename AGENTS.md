# NodeControl Website — Agent Brief

This file is the standing brief for any bot or AI agent making changes to this
repository. Read it fully before editing anything. When an instruction from a
human conflicts with this file, the human wins; when page content conflicts
with it, this file wins.

## What this is

This repo is the public website for **NodeControl** (nodecontrol.io): a
desktop network-operations tool for network engineers, built by The Promised
LAN. The site is plain static HTML/CSS/JS — no
framework, no build step.

**NodeControl in one paragraph:** it runs on an engineer's laptop and talks to
their switches, routers and firewalls over SSH and vendor APIs. It discovers
the network, draws L2/L3/WAN topology maps, finds any MAC or IP down to the
switch port, backs up configs, pushes changes, and ships a multi-vendor
terminal. Nothing is installed on the devices, nothing goes to a cloud — all
data stays on the laptop. Supported vendors: Cisco IOS/IOS-XE/NX-OS, Meraki,
Palo Alto, HP/Aruba, Juniper, Arista, Dell, Extreme.

## What the site should say

- **Lead with the full product**: discovery, topology, push at scale,
  and compliance. Scheduled backups come with Node Control Server, not
  the current desktop editions. Privacy and self-containment (no
  Catalyst Center, no agents on the devices, no cloud) stay in the pitch.
- **Professional is the main product.** Pro-only cards stay labelled, so it
  is clear what Free Edition includes. Free stays easy to reach: one
  secondary hero CTA, the free section, and the form.
- **Free Edition** is free for up to 25 devices. Don't write 'no time limit' or 'not a trial' in long-lived copy.
  Say so on the free section. Do not make the page all about Free.
- **Professional includes bring-your-own AI.** Lead with "Bring your own
  AI provider". It uses the user's own API key. There is no Node Control
  AI subscription and no markup. The providers are Anthropic, OpenAI,
  Google Gemini, xAI Grok, any OpenAI-compatible endpoint, or local
  Ollama (or your own on-prem backend). Do not make Claude the headline.
- **The AI edition is a separate product.** Nine specialist agents on
  infrastructure you host. No price, no buy button, no download. The badge
  is "Coming to customers soon". Register interest uses the existing
  contact section. Do not describe it as unfinished.
- Pro checkout is live on the site. "Subscribe to Pro" posts to
  `POST /api/checkout`, using Node Control Ltd's Stripe account. Prices
  are £25/mo and £255/yr, with a launch price of £10/mo and £99/yr until 18 March 2027, with no VAT added (the seller is not VAT
  registered). The site footer, terms and privacy name Node Control Ltd
  as seller and data controller.

**Voice:** first person, plain, specific, written for network engineers who
hate marketing. No hype, no exclamation marks, no buzzwords. Short declarative
sentences. If a claim can't be made concretely, don't make it.

The homepage title must stay "Node Control | Network Operations App for Network Engineers."
The homepage H1 must stay "Built by Network Engineers for Network Engineers."
Do not change the title or the H1 without Mike's own approval.

## Deployment model — read this twice

- **`main` is production.** GitHub Pages serves `main` (root path) at
  nodecontrol.io behind Cloudflare. Every push to `main` deploys immediately.
- Therefore: **never commit directly to `main`.** Branch from `main`, open a
  pull request, and wait for human approval before merging.
- **Everything committed here is publicly served.** Never add credentials,
  tokens, databases, customer data, or anything else sensitive to this repo,
  on any branch.

## Repo layout

| Path | What it is | Can the bot edit it? |
|---|---|---|
| `index.html` | The entire landing page | Yes — content changes |
| `css/style.css` | All landing-page styles | Yes — bump the `?v=` cache-buster in `index.html` when you change it |
| `js/main.js` | Nav, scroll-spy, download/verification flow, Stripe | **Only with explicit instruction** — and bump its `?v=` cache-buster in `index.html` when it changes, or Cloudflare keeps serving the old file |
| `docs/` | Documentation site (generated from markdown sources) | Yes — content changes |
| `images/` | Logos, screenshots, banners | Yes — adding/replacing images |
| `backend/` | Flask licence API source. The Spark reads `~/node-control-website/.env`. Editing it here does not deploy it | **No**, unless the owner explicitly approves a backend change |
| `CNAME` | Custom-domain binding for GitHub Pages | **No** |
| `AGENTS.md` | This brief | Only to keep it accurate |

## Hard rules — do not break these

1. **The free-download flow is load-bearing.** The form asks for email and
   platform. Company is optional. There is no name field. Submit returns the
   download on the page. A one-click email link confirms the address
   afterwards. An unverified Free licence still activates the app. The
   6-digit endpoint remains for a page that is already open, and its
   elements stay in the page, hidden. These element IDs stay:
   `freeRequestForm`, `reqEmail`, `reqPlatform`, `reqCompany`, `reqSubmitBtn`,
   `reqResult`, `verifySection`, `verifyCode`, `verifyBtn`, `verifyResult`,
   `resendBtn`, `downloadCodeSection`, `revealedCode`, `redeemCode`,
   `redeemBtn`, `redeemResult`. Do not rename or remove them. `reqName` is
   not on the page.
2. **Never hardcode release version numbers** in download URLs or copy. Free
   Edition installer URLs come from the backend, which resolves the latest
   release of `miketpl/node-control-releases-free` at request time. That repo
   and `miketpl/node-control-releases-pro` are private. The server reads them
   with `RELEASES_READ_PAT` and returns a short-lived signed link. Do not
   call those release APIs from the website without a token.
3. **Pricing figures, Stripe attributes (`data-stripe-link`,
   `data-requires-license`), and contact email addresses** change only on
   explicit human instruction.
4. **Section anchor IDs** (`#hero`, `#features`, `#screenshots`, `#watcher`,
   `#download`, `#free-edition`, `#pricing`, `#ai`, `#docs`, `#contact`) are
   referenced by the nav, footer, and external links. Keep them stable.
5. Keep pages working with no JavaScript errors: `js/main.js` is one IIFE, so
   a single syntax error kills the nav and the whole download flow.

## Working practice

- Branch naming: short and descriptive, e.g. `update-screenshots`,
  `fix-docs-typo`.
- Preview locally with `python3 -m http.server 8000` from the repo root.
  Local previews call the **live** API (real emails, real license records) —
  don't submit the request form with made-up addresses; test form plumbing
  only when asked.
- Prefer small, single-purpose commits with messages that say *why*.
- If a change needs the backend, the hero banner image re-exported, DNS, or
  anything outside this repo: stop and report instead of improvising.

## Current state / known issues (2026-10-17)

- The launch copy rewrite (new hero, Free Edition feature list, AI section
  below Pricing) and the direct-download redeem flow (auto-start installer
  with fallback link) are both merged to `main` and live.
- `images/hero-banner.png` still has "AUTOMATE EVERYTHING" baked into the
  image. Leave it.
- macOS minimum version is not confirmed. Cards say "macOS (Apple silicon
  and Intel)" and do not state a version. The install doc still says macOS
  11 Big Sur or later. Confirm with the developer before changing either.
- Professional is £25/mo or £255/yr. The launch price until 18 March 2027 is £10/mo or £99/yr (£8.25/mo billed
  annually, save 17.5%). No VAT is added (the seller is not VAT
  registered). Pro checkout is live on the site. "Subscribe to Pro" posts to
  `POST /api/checkout`, using Node Control Ltd's Stripe account. The site
  footer, terms and privacy name Node Control Ltd as seller and data
  controller. Do not point Pro buttons at a GitHub release. Professional
  AI is bring-your-own: Anthropic, OpenAI, Google Gemini, xAI Grok, any
  OpenAI-compatible endpoint, or local Ollama (or your own on-prem
  backend). The AI edition badge is "Coming to customers soon", with no
  price, buy button, or download. The old `?paid=true&download=`
  redirect has been removed.
- `privacy.html` and `terms.html` are drafts pending review. Do not remove
  the draft notice or fill `[PLACEHOLDER]` markers without the owner.
