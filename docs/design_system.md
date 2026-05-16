# OtoAI Design System

The Stitch prototype uses a clinical dashboard direction named **Clinical Precision**. The
visual language is quiet, dense, and medical rather than promotional.

## Design Goals

- Prioritize diagnostic information over decoration.
- Keep upload, prediction, image quality, attention map, and report output visible together.
- Use compact cards and restrained color so clinical imagery remains the focus.
- Make limitations and clinician-review cues visible without alarming the user.

## Visual Direction

- Background: very light blue-white surface.
- Primary accent: clinical blue.
- Secondary accent: teal for status and supportive signals.
- Typography: Inter for interface text and JetBrains Mono for model/data values.
- Shapes: low-radius cards and controls, generally 4-8 px.
- Layout: dashboard-first, with sidebar navigation and dense report panels.

## Prototype Screens

### Diagnostic Dashboard

![OtoAI dashboard prototype](../assets/otoai_dashboard.png)

### Analysis Report

![OtoAI report prototype](../assets/otoai_report_screen.png)

## Implementation Note

The current working app is implemented in Streamlit for fast ML demonstration. The Stitch
screens are used as a visual target for future UI refinement or a React/Tailwind frontend.

