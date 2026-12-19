# Hikori Dev — Brand Guidelines

Official visual identity and usage guide for **Hikori Dev** (`hikori-dev`), an independent mobile app studio building privacy-first, offline-capable Flutter apps for Android and iOS.

> **Core rule:** All brand assets are derived from the approved master logo (`brand/source/hikori-logo-master.jpg`). Do not redraw, distort, recolor, or replace the isometric **H** monogram.

---

## 1. Logo System

| Variant | File | Best Used For |
| --- | --- | --- |
| **Master (Source)** | `brand/source/hikori-logo-master.jpg` | Archival reference (`2000×2000`) |
| **Avatar (1024)** | `brand/icons/hikori-avatar-1024.png` | GitHub org profile picture, high-res store/press profiles |
| **Avatar (512)** | `brand/icons/hikori-avatar-512.png` | Social profiles, documentation icons |
| **Mark (Transparent)** | `brand/icons/hikori-mark-transparent.png` | Compositing on `#0E121B` or dark surfaces |
| **Stacked Lockup (Dark)** | `brand/logos/hikori-stacked-dark.png` | Square dark placements, splash/cover slides (`1024×1024`) |
| **Horizontal Lockup (Dark)** | `brand/logos/hikori-lockup-dark.png` | Dark headers, READMEs, pitch decks (`1200×360`) |
| **Horizontal Lockup (Light)** | `brand/logos/hikori-lockup-light.png` | Light documents, press kits, white backgrounds (`1200×360`) |
| **GitHub Org Banner** | `brand/banners/hikori-github-banner.png` | `hikori-dev/.github` profile README header (`1280×360`) |
| **Open Graph / Social Preview** | `brand/banners/hikori-og-1280x640.png` | GitHub Social Preview, web OG meta tags (`1280×640`) |
| **Web Icons & Favicon** | `brand/icons/hikori-favicon.ico`, `favicon-32x32.png`, `favicon-192x192.png`, `apple-touch-icon.png` | Static sites, docs, web portals |

### Clear Space & Light/Dark Rules
- Maintain clear space around the **H** mark equal to at least **20%** of its height on all sides.
- On **dark backgrounds**, use `#0E121B` (or deeper neutral darks) so the white facets and subtle amber warmth remain sharp.
- On **light backgrounds** (`#F8FAFC` / `#FFFFFF`), **always** use the badge-contained horizontal lockup (`hikori-lockup-light.png`) so the white interlaced ribbon of the **H** mark does not lose contrast.
- Never place the transparent **H** mark directly over busy photography or pure white without its `#0E121B` container.

---

## 2. Color Palette

Sampled directly from the approved master logo swatches and isometric facets:

| Token | Role | Hex | RGB |
| --- | --- | --- | --- |
| `--hikori-bg` | Obsidian Navy (primary canvas) | `#0E121B` | `14, 18, 27` |
| `--hikori-surface` | Dark Surface (cards/pills) | `#161B26` | `22, 27, 38` |
| `--hikori-border` | Subtle Border | `#252C3B` | `37, 44, 59` |
| `--hikori-amber` | Brand Amber (primary accent swatch) | `#F29A12` | `242, 154, 18` |
| `--hikori-amber-light` | Amber Highlight (facets/active labels) | `#F6AD44` | `246, 173, 68` |
| `--hikori-amber-deep` | Amber Deep (facet shadow) | `#C97725` | `201, 119, 37` |
| `--hikori-slate` | Slate Gray (brand swatch/meta text) | `#636D77` | `99, 109, 119` |
| `--hikori-slate-light` | Muted Silver (secondary text on dark) | `#94A0AD` | `148, 160, 173` |
| `--hikori-white` | Pure White (primary text/brand swatch) | `#FFFFFF` | `255, 255, 255` |
| `--hikori-light-canvas` | Light Canvas (docs/light lockup) | `#F8FAFC` | `248, 250, 252` |
| `--hikori-light-muted` | Light Secondary Text | `#475569` | `71, 85, 105` |

```css
:root {
  --hikori-bg: #0E121B;
  --hikori-surface: #161B26;
  --hikori-border: #252C3B;
  --hikori-amber: #F29A12;
  --hikori-amber-light: #F6AD44;
  --hikori-amber-deep: #C97725;
  --hikori-slate: #636D77;
  --hikori-slate-light: #94A0AD;
  --hikori-white: #FFFFFF;
  --hikori-light-canvas: #F8FAFC;
  --hikori-light-muted: #475569;
}
```

> **Contrast note:** On `#0E121B`, `#FFFFFF` exceeds `18:1`, `#94A0AD` exceeds `6.8:1`, and `#F6AD44` exceeds `9.6:1` (WCAG AAA/AA compliant for UI text and labels).

---

## 3. Typography

- **Wordmark:** `HIKORI` (uppercase, geometric sans, preserved directly from the master artwork).
- **Descriptor:** `SOFTWARE STUDIO` / `DEV · SOFTWARE STUDIO` (uppercase, generous letter-spacing `0.22em–0.28em`).
- **UI & Editorial Sans (recommended):** `Avenir Next` (macOS/iOS native) or `Inter` / `Plus Jakarta Sans` (web/cross-platform):
  - Medium (`500`) for subtitles and section eyebrows.
  - Regular (`400`) for body copy and taglines.
- **Technical / Badge Mono:** `SF Mono` / `JetBrains Mono` for pills (`PRIVACY-FIRST`, `OFFLINE-FIRST`, `FLUTTER`) and metadata labels.

---

## 4. Brand Voice & Messaging

- **Tone:** Calm, precise, engineering-led, transparent. No hype, no dark patterns, no buzzword bloat.
- **One-line descriptor:** *Independent mobile app studio building privacy-first, offline-capable Flutter apps.*
- **Core pillars:**
  - **Offline-first** — core flows work reliably on-device without depending on a network connection.
  - **Privacy by design** — minimal data collection, client-side encryption for personal cloud data, and explicit consent flows.
  - **Clean engineering** — feature-first architecture, immutable state, automated quality checks, and multi-language localization.
  - **Sustainable infrastructure** — isolated per-app environments designed to stay lean and predictable.

---

## 5. Regenerating Assets

All derived assets are reproducibly generated from `brand/source/hikori-logo-master.jpg`:

```bash
python3 brand/generate_assets.py
```

Requires Python 3 and Pillow (`PIL`).
