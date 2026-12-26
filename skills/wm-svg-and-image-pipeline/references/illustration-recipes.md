# Illustration and texture recipes

All `svg` blocks below are rendered by the repository tests to confirm they are valid and non-blank. Replace colours with palette tokens.

## Contents
1. Brand ghost layer
2. Grain overlay
3. Duotone filter
4. Halftone gradient
5. Line draw animation
6. Social card with measured text
7. Seeded randomness in your own generators
8. Icon sprite

## 1. Brand ghost layer

A very large logo or monogram, rotated, blurred and at 6 to 10 percent opacity behind the content. It adds brand presence and depth without competing with text. Check text contrast against the final composite.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
  <defs>
    <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>
    <symbol id="mark" viewBox="0 0 100 100"><path d="M10 80 L50 10 L90 80 Z M30 80 L50 45 L70 80 Z" fill-rule="evenodd"/></symbol>
  </defs>
  <rect width="1200" height="630" fill="#14120f"/>
  <g opacity="0.09" filter="url(#soft)" transform="rotate(-10 840 330)"><use href="#mark" x="470" y="-20" width="700" height="700" fill="#f4ecde"/></g>
  <text x="80" y="330" font-family="Georgia, serif" font-size="88" fill="#f4ecde" data-max-width="760">Quiet harbours</text>
</svg>
```

Variations: tile the mark at several scales with different opacities; clip the ghost to the right half; add a second ghost in the accent colour at 4 percent.

## 2. Grain overlay

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450" width="800" height="450">
  <defs><filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="table" tableValues="0 0.12"/></feComponentTransfer></filter></defs>
  <rect width="800" height="450" fill="#e56452"/>
  <rect width="800" height="450" filter="url(#grain)" style="mix-blend-mode:multiply"/>
</svg>
```

Rasterise grain once and reuse it as a tiled PNG/WebP overlay on the page instead of running the filter live on large areas.

## 3. Duotone filter

Maps a photo's luminance between a shadow colour and a highlight colour so every image matches the palette. Values are 0 to 1 channels: shadow `#14120f` = `0.078 0.071 0.059`, highlight `#f4ecde` = `0.957 0.925 0.871`.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 240" width="400" height="240">
  <defs>
    <linearGradient id="demo" x1="0" x2="1"><stop offset="0" stop-color="#222"/><stop offset="0.5" stop-color="#888"/><stop offset="1" stop-color="#eee"/></linearGradient>
    <filter id="duo" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/>
      <feComponentTransfer><feFuncR type="table" tableValues="0.078 0.957"/><feFuncG type="table" tableValues="0.071 0.925"/><feFuncB type="table" tableValues="0.059 0.871"/></feComponentTransfer></filter>
  </defs>
  <rect width="400" height="240" fill="url(#demo)" filter="url(#duo)"/>
</svg>
```

In HTML apply `filter: url(#duo)` to an `img`. Provide an unfiltered fallback for users who need the original image (product photos).

## 4. Halftone gradient

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 300" width="600" height="300">
  <defs>
    <pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="7" cy="7" r="3.4" fill="#c94636"/></pattern>
    <linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
    <mask id="m"><rect width="600" height="300" fill="url(#fade)"/></mask>
  </defs>
  <rect width="600" height="300" fill="#f6f1e8"/>
  <rect width="600" height="300" fill="url(#dots)" mask="url(#m)"/>
</svg>
```

Use halftone sparingly and only when the brand's character is print-like; it is not a default background.

## 5. Line draw animation

`pathLength="1"` normalises the length so no measuring is needed.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 200" width="400" height="200">
  <style>
    .draw { fill: none; stroke: #2e6c6b; stroke-width: 4; stroke-linecap: round; stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 1.6s cubic-bezier(.2,.7,.2,1) forwards; }
    @keyframes draw { to { stroke-dashoffset: 0; } }
    @media (prefers-reduced-motion: reduce) { .draw { animation: none; stroke-dashoffset: 0; } }
  </style>
  <rect width="400" height="200" fill="#f6f1e8"/>
  <path class="draw" pathLength="1" d="M20 150 C 90 20, 160 20, 200 100 S 320 180, 380 40"/>
</svg>
```

## 6. Social card with measured text

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
  <rect width="1200" height="630" fill="#f6f1e8"/>
  <rect x="0" y="0" width="24" height="630" fill="#c94636"/>
  <text x="90" y="260" font-family="Georgia, serif" font-size="84" fill="#23201b" data-max-width="980">Books kept for small harbours</text>
  <text x="90" y="350" font-family="Arial, sans-serif" font-size="34" fill="#5b5754" data-max-width="980">Bookkeeping and payroll for marinas and co-operatives</text>
  <text x="90" y="560" font-family="Arial, sans-serif" font-size="28" fill="#5b5754" data-max-width="600">harbourledger.example</text>
</svg>
```

Process: `embed_font.py` for brand fonts, `svg_fit_check.py` to confirm every line fits, `render_svg.py ... --scale 1` to 1200x630, then compress. Wrap long titles manually in separate `<text>` lines and measure each.

## 7. Seeded randomness in your own generators

Deterministic art is reviewable and reproducible. In Python use `random.Random(seed)`; in JavaScript use a small PRNG:

```js
function mulberry32(a) { return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const rand = mulberry32(7);
```

Never use unseeded `Math.random()` in scenes that must render identically (video frames, poster builds).

## 8. Icon sprite

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="96" height="96" fill="none" stroke="#23201b" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
  <rect width="24" height="24" fill="#f6f1e8" stroke="none"/>
  <path d="M4 17 L12 5 L20 17 Z"/><path d="M8 17 L12 11 L16 17"/>
</svg>
```

Use a `<symbol id="icon-x" viewBox="0 0 24 24">` per icon in one hidden sprite and reference with `<svg class="icon"><use href="#icon-x"/></svg>`, colouring through `stroke="currentColor"`.
