---
name: Sage & Stone
colors:
  surface: '#f7faf4'
  surface-dim: '#d3dcd3'
  surface-bright: '#f7faf4'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f0f5ee'
  surface-container: '#e9f0e8'
  surface-container-high: '#e3eae2'
  surface-container-highest: '#dce5db'
  on-surface: '#2c342e'
  on-surface-variant: '#59615a'
  inverse-surface: '#0b0f0c'
  inverse-on-surface: '#9a9e99'
  outline: '#747d75'
  outline-variant: '#abb4ac'
  surface-tint: '#386948'
  primary: '#386948'
  on-primary: '#e8ffe9'
  primary-container: '#b9efc5'
  on-primary-container: '#2a5b3b'
  inverse-primary: '#bef5ca'
  secondary: '#665e53'
  on-secondary: '#fff8f2'
  secondary-container: '#ece1d3'
  on-secondary-container: '#585146'
  tertiary: '#745c27'
  on-tertiary: '#fff8f1'
  tertiary-container: '#fad998'
  on-tertiary-container: '#614b18'
  error: '#a83836'
  on-error: '#fff7f6'
  error-container: '#fa746f'
  on-error-container: '#6e0a12'
  primary-fixed: '#b9efc5'
  primary-fixed-dim: '#abe1b7'
  on-primary-fixed: '#15482a'
  on-primary-fixed-variant: '#346544'
  secondary-fixed: '#ece1d3'
  secondary-fixed-dim: '#ded3c5'
  on-secondary-fixed: '#453e34'
  on-secondary-fixed-variant: '#625a50'
  tertiary-fixed: '#fad998'
  tertiary-fixed-dim: '#ebcb8b'
  on-tertiary-fixed: '#4d3806'
  on-tertiary-fixed-variant: '#6c5421'
  primary-dim: '#2b5d3c'
  secondary-dim: '#595248'
  tertiary-dim: '#67501c'
  error-dim: '#67040d'
  background: '#f7faf4'
  on-background: '#2c342e'
  surface-variant: '#dce5db'
typography:
  headline-lg:
    fontFamily: Literata
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
  headline-md:
    fontFamily: Literata
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  body-lg:
    fontFamily: Nunito Sans
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: Nunito Sans
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-md:
    fontFamily: Nunito Sans
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.5px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  base: 8px
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  gutter: 16px
  margin-mobile: 16px
  margin-desktop: 32px
---

# Design System: Sage & Stone

## Brand & Style
The brand identity has shifted from a high-energy, vibrant aesthetic to one of organic stability and intellectual calm. The personality is grounded, sophisticated, and reliable, evoking the feeling of a modern architectural studio or a high-end botanical journal.

The design style is **Corporate / Modern** with a touch of **Minimalism**. It prioritizes clarity and intentionality, using a palette inspired by nature to create an atmosphere of focus and trustworthiness. It avoids unnecessary flourishes, relying on excellent typography and a balanced "tonal spot" color application to guide the user's eye.

## Colors
The color palette is rooted in an earthy, professional spectrum. 

- **Primary (#4a7c59):** A deep forest green used for key actions, branding, and primary states. It represents growth and stability.
- **Secondary (#6b6358):** A warm stone taupe used for less prominent interface elements and balanced accents.
- **Tertiary (#c4a66a):** A muted gold/ochre used sparingly for highlighting specific callouts or providing contrast to the cooler greens.
- **Neutral (#4a4e4a):** A charcoal with green undertones, ensuring that text and structural lines feel integrated with the organic palette rather than being stark black.

The system uses a **Tonal Spot** variant, ensuring that secondary and tertiary accents are harmonized with the primary seed color for a cohesive, sophisticated look.

## Typography
The typography strategy pairs a sophisticated serif for headlines with a highly legible sans-serif for functional text.

- **Headlines (Literata):** A contemporary serif that adds a layer of editorial prestige and "human" feel to the interface.
- **Body & Labels (Nunito Sans):** A clean, friendly sans-serif with a high x-height, ensuring excellent readability across all device types and sizes.

The contrast between the traditional feel of Literata and the modern efficiency of Nunito Sans reflects the brand's balance of heritage and innovation.

## Layout & Spacing
The system utilizes a **Fluid Grid** model based on an 8px square rhythm. This ensures a consistent vertical cadence and mathematical harmony between elements.

- **Margins:** 16px on mobile devices, scaling to 32px or more on desktop to allow the layout to breathe.
- **Gutters:** Standardized at 16px to maintain clear separation of content blocks.
- **Rhythm:** All padding and margins should be increments of the 8px base unit. Large sections should use 32px or 24px spacing to emphasize the minimalist, airy brand feel.

## Elevation & Depth
Depth is communicated through **Tonal Layers** and subtle **Ambient Shadows**. 

Rather than heavy shadows, the system uses variations in surface color (using the neutral and primary-tonal palettes) to indicate hierarchy. When shadows are necessary for high-elevation components like modals or floating action buttons, they are extra-diffused with low opacity and a slight tint of the neutral color to maintain the organic, grounded feel.

## Shapes
The shape language is **Rounded**, moving away from sharp edges to create a more approachable and comfortable user experience.

- **Standard Elements:** Buttons and input fields use a 0.5rem (8px) corner radius.
- **Large Containers:** Cards and larger surfaces use a 1rem (16px) corner radius.
- **Circular Elements:** Chips and specific iconography containers may use a fully rounded "pill" shape where appropriate.

## Components
- **Buttons:** Use the Primary green for high-priority actions with white or high-contrast cream text. Secondary actions use the Stone Taupe or outlined variants.
- **Cards:** Subtle borders using the Neutral palette or light tonal backgrounds. Corner radius is 1rem.
- **Input Fields:** 0.5rem roundedness with a clear Neutral-tinted border that shifts to Primary green on focus.
- **Chips/Labels:** Use the Tonal Spot variations of the primary and tertiary colors to provide category differentiation without breaking the color harmony.