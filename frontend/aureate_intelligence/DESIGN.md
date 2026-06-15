---
name: Aureate Intelligence
colors:
  surface: '#151310'
  surface-dim: '#151310'
  surface-bright: '#3c3935'
  surface-container-lowest: '#100e0b'
  surface-container-low: '#1e1b18'
  surface-container: '#221f1c'
  surface-container-high: '#2c2926'
  surface-container-highest: '#373431'
  on-surface: '#e8e1dc'
  on-surface-variant: '#d0c5b7'
  inverse-surface: '#e8e1dc'
  inverse-on-surface: '#33302c'
  outline: '#998f83'
  outline-variant: '#4d463b'
  surface-tint: '#e0c295'
  primary: '#f3d5a6'
  on-primary: '#3f2d0c'
  primary-container: '#d6b98c'
  on-primary-container: '#5e4925'
  inverse-primary: '#715b35'
  secondary: '#e1c296'
  on-secondary: '#402d0d'
  secondary-container: '#594321'
  on-secondary-container: '#cfb086'
  tertiary: '#cdd9f8'
  on-tertiary: '#243048'
  tertiary-container: '#b1bddb'
  on-tertiary-container: '#404c65'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#fddeaf'
  primary-fixed-dim: '#e0c295'
  on-primary-fixed: '#271900'
  on-primary-fixed-variant: '#584320'
  secondary-fixed: '#ffddb0'
  secondary-fixed-dim: '#e1c296'
  on-secondary-fixed: '#281800'
  on-secondary-fixed-variant: '#594321'
  tertiary-fixed: '#d8e2ff'
  tertiary-fixed-dim: '#bac6e5'
  on-tertiary-fixed: '#0f1b32'
  on-tertiary-fixed-variant: '#3b4760'
  background: '#151310'
  on-background: '#e8e1dc'
  surface-variant: '#373431'
typography:
  display-lg:
    fontFamily: Hanken Grotesk
    fontSize: 48px
    fontWeight: '600'
    lineHeight: '1.1'
    letterSpacing: 0.02em
  display-lg-mobile:
    fontFamily: Hanken Grotesk
    fontSize: 32px
    fontWeight: '600'
    lineHeight: '1.2'
    letterSpacing: 0.02em
  headline-md:
    fontFamily: Hanken Grotesk
    fontSize: 24px
    fontWeight: '500'
    lineHeight: '1.4'
    letterSpacing: 0.01em
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.6'
    letterSpacing: '0'
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.6'
    letterSpacing: '0'
  label-caps:
    fontFamily: JetBrains Mono
    fontSize: 12px
    fontWeight: '500'
    lineHeight: '1.0'
    letterSpacing: 0.15em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  unit: 8px
  container-max: 1440px
  gutter: 24px
  margin-desktop: 64px
  margin-mobile: 20px
---

## Brand & Style

The design system is engineered for a high-stakes, executive-tier AI platform. It targets ambitious professionals and C-suite users who value discretion, precision, and technological sophistication. The brand personality is "The Silent Architect"—powerful, refined, and effortlessly capable.

The design style is a hybrid of **Luxury Minimalism** and **Refined Glassmorphism**. It avoids the frenetic energy of typical startups in favor of a calm, "Obsidian-and-Gold" aesthetic. Every interface element should feel like a bespoke piece of hardware, utilizing deep layering, subtle translucency, and precise hairline borders to create an environment of digital exclusivity.

## Colors

The palette is anchored in a monochromatic deep navy foundation to provide maximum contrast for the champagne gold accents. 

- **Primary (Champaign Gold):** Reserved for high-intent actions, progress completion, and primary branding elements.
- **Secondary (Muted Gold):** Used for hover states, secondary icons, and decorative borders to provide depth without competing with the primary call-to-action.
- **Surface (Dark Charcoal):** The base for all "Glass" containers. It should be applied with a 70-80% opacity to allow background blurs to emerge.
- **Accent Neutral:** Use `#242D42` for inactive states and subtle divider lines to maintain the dark-mode integrity without resorting to pure black.

## Typography

This design system utilizes a tiered typographic approach to balance modern tech with editorial luxury. 

**Hanken Grotesk** serves as the display face; it should always be used with slightly increased letter spacing in titles to evoke a premium, "spaced out" feel. **Inter** handles all functional body text for maximum legibility in data-dense environments. **JetBrains Mono** is introduced sparingly for labels and AI-generated metadata, reinforcing the "precision-engineered" nature of the AI.

All headings should favor a "Regular" or "Medium" weight rather than "Bold" to maintain an air of sophistication.

## Layout & Spacing

The layout philosophy follows a **Fixed-Fluid Hybrid**. Content is centered within a 1440px maximum width container on desktop, but margins are generous (64px) to create a sense of breathing room and "gallery" style display.

- **Navigation:** A "Top Ribbon" layout. The nav bar should be fixed to the top, utilizing the Glassmorphism effect with a `1px` bottom border in `#D6B98C` at 10% opacity.
- **Grids:** Use a 12-column grid for dashboards. AI-generated insights should typically occupy 8 columns (centered) or 4-column cards in a row.
- **Vertical Rhythm:** Utilize an 8px base unit. Component padding should be "airy"—never use less than 24px of internal padding for cards.

## Elevation & Depth

Hierarchy is established through **Luminance and Blur** rather than traditional drop shadows.

1.  **Level 0 (Background):** Pure `#0B1020`.
2.  **Level 1 (Cards):** Surface color at 80% opacity, `backdrop-filter: blur(12px)`, and a `1px` solid border using a gradient from `#D6B98C` (20% opacity) to transparent.
3.  **Level 2 (Modals/Popovers):** Surface color at 95% opacity, `backdrop-filter: blur(20px)`, with a soft ambient shadow: `0 20px 40px rgba(0,0,0,0.4)`.

The "AI Orb" elements should use a radial gradient glow rather than a shadow, creating a "light-source" effect that interacts with surrounding glass panels.

## Shapes

The design system uses a "Refined Geometric" shape language. 

- **Primary Radius:** 0.5rem (8px). This is used for all standard cards and input fields to maintain a crisp, professional look.
- **Large Radius:** 1.5rem (24px). Used for major section containers or "hero" AI components to soften the layout.
- **Interactive Elements:** Buttons should use the 8px radius. Avoid pill-shapes for buttons to stay within the "Professional/SaaS" realm rather than "Consumer/Social."

## Components

### Buttons
- **Primary:** Solid Champagne Gold (`#D6B98C`) with Dark Navy text. No shadows; use a subtle "inner glow" on hover.
- **Ghost:** Transparent background with a 1px Gold border. Text is Off-white.

### Dark Glass Cards
All cards must feature `backdrop-filter: blur(12px)`. The top-left corner should have a subtle 1px highlight to simulate light hitting an edge. Internal padding is strictly 32px for premium layout spacing.

### AI Progress Indicators
Instead of standard bars, use thin, 2px gold lines that animate with a "shimmer" effect. Pair with a small "AI Orb"—a 12px circle with a radial gradient from `#D6B98C` to transparent—that floats near active data points.

### Inputs
Fields are dark-hollowed (`#0B1020`) with 1px borders. Focus states should transition the border to full opacity Gold and add a faint outer glow (`0 0 8px rgba(214, 185, 140, 0.3)`).

### Data Visualizations
Charts should use "Champagne Gold" for the primary data thread and "Muted Gold" for secondary comparisons. Background grid lines in charts should be kept at 5% opacity to remain almost invisible.