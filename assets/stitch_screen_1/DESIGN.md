---
name: Clinical Precision
colors:
  surface: '#f8f9ff'
  surface-dim: '#cbdbf5'
  surface-bright: '#f8f9ff'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#eff4ff'
  surface-container: '#e5eeff'
  surface-container-high: '#dce9ff'
  surface-container-highest: '#d3e4fe'
  on-surface: '#0b1c30'
  on-surface-variant: '#3f4850'
  inverse-surface: '#213145'
  inverse-on-surface: '#eaf1ff'
  outline: '#707881'
  outline-variant: '#bfc7d2'
  surface-tint: '#006398'
  primary: '#006194'
  on-primary: '#ffffff'
  primary-container: '#007bb9'
  on-primary-container: '#fdfcff'
  inverse-primary: '#93ccff'
  secondary: '#006a61'
  on-secondary: '#ffffff'
  secondary-container: '#86f2e4'
  on-secondary-container: '#006f66'
  tertiary: '#894d00'
  on-tertiary: '#ffffff'
  tertiary-container: '#ac6200'
  on-tertiary-container: '#fffbff'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#cce5ff'
  primary-fixed-dim: '#93ccff'
  on-primary-fixed: '#001d31'
  on-primary-fixed-variant: '#004b73'
  secondary-fixed: '#89f5e7'
  secondary-fixed-dim: '#6bd8cb'
  on-secondary-fixed: '#00201d'
  on-secondary-fixed-variant: '#005049'
  tertiary-fixed: '#ffdcc0'
  tertiary-fixed-dim: '#ffb875'
  on-tertiary-fixed: '#2d1600'
  on-tertiary-fixed-variant: '#6b3b00'
  background: '#f8f9ff'
  on-background: '#0b1c30'
  surface-variant: '#d3e4fe'
typography:
  display-lg:
    fontFamily: Inter
    fontSize: 36px
    fontWeight: '700'
    lineHeight: 44px
    letterSpacing: -0.02em
  headline-md:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: -0.01em
  headline-sm:
    fontFamily: Inter
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  body-sm:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '400'
    lineHeight: 18px
  label-bold:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.05em
  label-md:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
  mono-data:
    fontFamily: JetBrains Mono
    fontSize: 13px
    fontWeight: '500'
    lineHeight: 18px
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  unit: 4px
  container-padding: 24px
  gutter: 16px
  card-gap: 12px
  section-margin: 32px
---

## Brand & Style
The design system is engineered for the high-stakes environment of medical diagnostics and patient monitoring. The brand personality is rooted in **Clinical Precision**: it is authoritative, technical, and unflinching. It prioritizes the reduction of cognitive load, ensuring that critical data points are immediately discernible without aesthetic distraction.

The visual style follows a **Modern Corporate** approach with a focus on data density. It utilizes high-contrast ratios to ensure accessibility and readability under varying clinical lighting conditions. The aesthetic is intentionally "quiet"—it steps back to allow medical imagery and telemetry to take center stage, using white space not just for beauty, but as a functional separator of complex information.

## Colors
The palette is built on a foundation of "Sanitized Neutrals." The primary `surface_background` is a cool, clinical white-gray that reduces screen glare. 

- **Primary Blue:** Used for essential actions and navigation, evoking trust and stability.
- **Secondary Teal:** Used for data visualization and technical indicators, providing a subtle distinction from primary actions.
- **Semantic Logic:** Status colors are high-chroma to ensure they "pop" against the neutral background. Green represents physiological normalcy, Amber indicates a need for review, and Red signals urgent pathology or system errors.
- **Contrast:** Text colors strictly adhere to WCAG AA standards against their respective backgrounds to ensure legibility for all clinicians.

## Typography
This design system utilizes **Inter** for its exceptional legibility and neutral character. It is a typeface designed for screens, making it ideal for the dense data tables and small-scale labels found in medical dashboards.

- **Scale:** A tight typographic scale is used to maintain high information density. 
- **Tabular Numerals:** For telemetry and lab values, monospaced numbers (or Inter's tabular features) are required to allow easy vertical scanning of data points.
- **Hierarchy:** Use `label-bold` for table headers and section titles to create a clear structural anchor for the eyes.

## Layout & Spacing
The layout employs a **Fixed Grid** model for the main dashboard content to ensure that widgets and data visualizations remain in predictable locations, which is vital for muscle memory in fast-paced environments.

- **Desktop:** A 12-column grid with 24px outer margins and 16px gutters.
- **Tablet:** Reflows to an 8-column grid; complex charts may switch to horizontal scrolling if necessary to preserve data integrity.
- **Rhythm:** An 8px linear scale (with 4px half-steps for tight components) governs all padding and margins. 
- **Density:** The "Compact" setting is the default. Padding within cards and list items is minimized to maximize the amount of visible data on a single viewport.

## Elevation & Depth
This design system avoids heavy shadows to prevent "visual mud." Instead, it uses **Tonal Layers** and **Low-Contrast Outlines** to define hierarchy.

- **Base Layer:** The global background color (`#F8FAFC`).
- **Surface Layer:** White cards (`#FFFFFF`) with a 1px border (`#E2E8F0`).
- **Active State:** A subtle, highly diffused shadow (0px 4px 6px rgba(0, 0, 0, 0.05)) is used only when a card is being dragged or hovered to indicate interactivity.
- **Separation:** Vertical and horizontal dividers in data tables should be 1px wide, using a light gray tint to maintain structure without breaking the flow of information.

## Shapes
The shape language is **Soft** and disciplined. A 4px (`0.25rem`) base radius is applied to buttons, input fields, and small UI components. This provides a modern touch while maintaining the "serious" feel of a technical instrument.

- **Cards:** Larger containers use an 8px (`0.5rem`) radius to soften the overall layout.
- **Buttons:** Avoid pill-shapes; stick to soft-rectangles to reinforce the professional, grid-aligned aesthetic.
- **Badges:** Use a slightly higher radius (up to 12px) for status badges to help them stand out as distinct, clickable or tappable objects from the rigid background grid.

## Components
- **Data Tables:** The core of the system. Rows should have a hover state background change. Column headers must include sort/filter indicators. Text should be vertically centered.
- **Compact Cards:** Used for patient summaries. They should contain a header area for primary stats and a "body" for secondary metadata.
- **Status Badges:** Small, high-contrast labels using the semantic color palette. Use subtle background tints (e.g., 10% opacity) with 100% opacity text for a refined look.
- **Input Fields:** Minimalist with a clear focus ring using the `primary_color`. Labels are always visible (never hidden in placeholders).
- **Primary Buttons:** Solid blue with white text. Secondary buttons use the teal accent or a ghost style with a blue outline.
- **Medical Icons:** Use a consistent 2px stroke weight. Icons should be functional and literal, avoiding overly stylized or abstract metaphors.