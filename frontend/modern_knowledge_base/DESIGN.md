---
name: Modern Knowledge Base
colors:
  surface: '#faf9fa'
  surface-dim: '#dbdadb'
  surface-bright: '#faf9fa'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f5f3f4'
  surface-container: '#efedee'
  surface-container-high: '#e9e8e9'
  surface-container-highest: '#e3e2e3'
  on-surface: '#1b1c1d'
  on-surface-variant: '#434653'
  inverse-surface: '#303031'
  inverse-on-surface: '#f2f0f1'
  outline: '#737784'
  outline-variant: '#c3c6d5'
  surface-tint: '#2259bf'
  primary: '#094cb2'
  on-primary: '#ffffff'
  primary-container: '#3366cc'
  on-primary-container: '#e7ebff'
  inverse-primary: '#b1c5ff'
  secondary: '#5a5f63'
  on-secondary: '#ffffff'
  secondary-container: '#dfe3e8'
  on-secondary-container: '#606569'
  tertiary: '#6d5e00'
  on-tertiary: '#ffffff'
  tertiary-container: '#bfab49'
  on-tertiary-container: '#4a3f00'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#d9e2ff'
  primary-fixed-dim: '#b1c5ff'
  on-primary-fixed: '#001946'
  on-primary-fixed-variant: '#00419d'
  secondary-fixed: '#dfe3e8'
  secondary-fixed-dim: '#c2c7cc'
  on-secondary-fixed: '#171c20'
  on-secondary-fixed-variant: '#42474b'
  tertiary-fixed: '#f9e37a'
  tertiary-fixed-dim: '#dcc661'
  on-tertiary-fixed: '#211b00'
  on-tertiary-fixed-variant: '#524600'
  background: '#faf9fa'
  on-background: '#1b1c1d'
  surface-variant: '#e3e2e3'
typography:
  headline-lg:
    fontFamily: Noto Serif
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
  headline-md:
    fontFamily: Noto Serif
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  label-md:
    fontFamily: Public Sans
    fontSize: 14px
    fontWeight: '500'
    lineHeight: 20px
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  base: 4px
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  gutter: 16px
  margin-mobile: 16px
  margin-desktop: 32px
---

# Design System: Modern Knowledge Base

## Brand & Style
The brand personality is authoritative, clear, and modern, evoking a sense of reliability and academic precision. It is designed for users who value information density and clarity over decorative flair.

The design style is **Corporate / Modern** with a slight editorial influence. It utilizes a sophisticated mix of serif headlines and sans-serif body text to create a hierarchy that feels both established and digitally native. The aesthetic focuses on functional elegance, using balanced white space and a structured grid to organize complex information environments.

## Colors
The color palette is rooted in a traditional scholarly blue, updated for modern digital accessibility.

- **Primary (#3366cc):** A vibrant yet professional blue used for primary actions, links, and key brand moments. It signifies trust and intelligence.
- **Secondary (#54595d):** A cool, slate grey used for supporting information and UI elements that require less emphasis than the primary blue.
- **Tertiary (#fee77e):** A soft yellow used sparingly for highlighting, warnings, or "save" states, providing a warm contrast to the cooler primary tones.
- **Neutral (#202122):** A deep, near-black charcoal used for primary text and core structural elements to ensure maximum legibility and a high-contrast reading experience.

## Typography
The typographic system uses a "superfamily" approach to distinguish between different types of content:

- **Headlines:** Set in **Noto Serif**. This adds a layer of traditional credibility and makes long-form headings more distinctive and readable.
- **Body:** Set in **Inter**. A highly legible sans-serif optimized for screens, ensuring that dense technical or informational text remains accessible.
- **Labels:** Set in **Public Sans**. Used for UI metadata, navigation elements, and buttons where a neutral, clean geometric face is required for functional clarity.

## Layout & Spacing
The layout follows a **Fluid Grid** model with standard 12-column breakpoints for desktop. 

- **Rhythm:** A 4px baseline grid governs all vertical spacing, ensuring consistent alignment between text and UI components.
- **Grid:** On desktop, use a max-width container of 1280px with 24px gutters. On mobile, margins reduce to 16px to maximize horizontal space for content.
- **Scaling:** Spacing scales linearly; large components (like hero sections) use `xl` (32px) padding, while dense data tables use `sm` (8px) internal padding.

## Elevation & Depth
Visual hierarchy is established through **Tonal Layers** and subtle, low-contrast outlines.

- **Surfaces:** Use flat colors with slight shifts in neutral tones to distinguish between the background and container layers.
- **Depth:** Avoid heavy shadows. Instead, use "ghost borders" (1px solid lines in a light neutral/grey) to define cards and input fields.
- **Focus:** When an element requires focus, use a 2px Primary Blue outline rather than a drop shadow to maintain the clean, modern aesthetic.

## Shapes
The shape language is **Soft**, balancing the traditional feel of the typography with modern UI expectations.

- **Base Radius:** All standard components (Buttons, Inputs, Cards) feature a 0.25rem (4px) corner radius.
- **Large Radius:** Larger containers or modal overlays may use a 0.5rem (8px) radius for a slightly friendlier appearance.
- **Functional Shapes:** Elements are generally rectangular with soft corners; pill shapes are avoided to maintain the professional, structured brand image.

## Components
- **Buttons:** Primary buttons use the Primary Blue (#3366cc) with white text and a 4px corner radius. Secondary buttons use a slate border and label-md typography.
- **Cards:** Cards are defined by a 1px border (#54595d at 20% opacity) rather than a shadow. They use Noto Serif for titles.
- **Chips/Tags:** Small, soft-cornered badges using the Tertiary Yellow (#fee77e) for highlights or light grey for neutral categories.
- **Inputs:** Clean, 4px rounded rectangles with Inter as the input text font. On focus, the border transitions to Primary Blue.
- **Lists:** High-density lists with subtle dividers, using Inter for content and Public Sans for metadata labels.