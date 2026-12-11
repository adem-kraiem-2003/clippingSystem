---
name: Clean Mint
colors:
  surface: '#f7faf9'
  surface-dim: '#d7dbda'
  surface-bright: '#f7faf9'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f1f4f3'
  surface-container: '#ebeeed'
  surface-container-high: '#e6e9e8'
  surface-container-highest: '#e0e3e2'
  on-surface: '#181c1c'
  on-surface-variant: '#3e4944'
  inverse-surface: '#2d3131'
  inverse-on-surface: '#eef1f0'
  outline: '#6e7a74'
  outline-variant: '#bdc9c2'
  surface-tint: '#006c53'
  primary: '#00644d'
  on-primary: '#ffffff'
  primary-container: '#0a7f63'
  on-primary-container: '#d1ffeb'
  inverse-primary: '#78d8b7'
  secondary: '#52625c'
  on-secondary: '#ffffff'
  secondary-container: '#d2e4dc'
  on-secondary-container: '#566660'
  tertiary: '#525a57'
  on-tertiary: '#ffffff'
  tertiary-container: '#6a7270'
  on-tertiary-container: '#eff7f4'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#95f5d3'
  primary-fixed-dim: '#78d8b7'
  on-primary-fixed: '#002117'
  on-primary-fixed-variant: '#00513e'
  secondary-fixed: '#d5e6df'
  secondary-fixed-dim: '#b9cac3'
  on-secondary-fixed: '#101e1a'
  on-secondary-fixed-variant: '#3b4a45'
  tertiary-fixed: '#dce4e1'
  tertiary-fixed-dim: '#c0c8c5'
  on-tertiary-fixed: '#161d1c'
  on-tertiary-fixed-variant: '#404846'
  background: '#f7faf9'
  on-background: '#181c1c'
  surface-variant: '#e0e3e2'
typography:
  headline-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 32px
    fontWeight: '600'
    lineHeight: 40px
  headline-lg-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 26px
    fontWeight: '600'
    lineHeight: 34px
  headline-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 22px
    fontWeight: '600'
    lineHeight: 28px
  headline-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 18px
    fontWeight: '500'
    lineHeight: 24px
  body-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 14px
    fontWeight: '500'
    lineHeight: 20px
  caption:
    fontFamily: Plus Jakarta Sans
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 16px
  caption-bold:
    fontFamily: Plus Jakarta Sans
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
rounded:
  sm: 0.5rem
  DEFAULT: 1rem
  md: 1.5rem
  lg: 2rem
  xl: 3rem
  full: 9999px
spacing:
  gutter: 1rem
  gutter-mobile: 0.75rem
  margin: 1.5rem
  margin-mobile: 1rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 1rem
  space-lg: 1.5rem
  space-xl: 2rem
---

## Brand & Style
The design system embodies a fresh, welcoming, and crisp conversational interface. Built around a "Clean Mint" motif, it marries modern utility with gentle, reassuring organic undertones. It addresses users navigating intelligent workflows and conversational AI, where readability, focus, and visual calm are essential. 

The aesthetic is Modern-Minimal with soft structural cues: generous negative space, gentle tinted surfaces, and friendly curved geometry that avoids harshness. Interactions should feel lightweight, responsive, and serene.

## Colors
The palette leverages crisp mint greens, cool botanical neutrals, and pure surfaces to create an open and lucid atmosphere. 

### Light Palette (Default)
- **Background**: `#F7FAF9` (Subtle mint tinted off-white canvas)
- **Surface**: `#FFFFFF` (Pure white for raised cards, sheets, and active panels)
- **Assistant Bubble / Container Low**: `#E9F1EE` (Soft tinted surface for AI/system turns)
- **Main Text / On Surface**: `#14201C` (Deep forest-slate delivering optimal contrast)
- **Secondary Text / Muted**: `#5B6B65` (Balanced sage gray for metadata, timestamps, and placeholders)
- **Primary Accent**: `#0A7F63` (Deep botanical mint for core actions, states, and user message bubbles)
- **User Message Text**: `#FFFFFF` (High contrast pure white on primary accent)
- **Outline / Border**: `#D3DED9` (Subtle boundary separation without visual clutter)
- **Error**: `#B3261E` (Clear, accessible semantic alert)

### Dark Palette
- **Background**: `#0E1513`
- **Surface**: `#151D1A`
- **Assistant Bubble / Container Low**: `#1F2A26`
- **Main Text**: `#E3ECE8`
- **Secondary Text**: `#93A39C`
- **Primary Accent**: `#4FD1A5` (Vibrant mint for dark mode visibility)
- **User Bubble**: `#0A7F63` with `#FFFFFF` text
- **Outline / Border**: `#2B3A34`
- **Error**: `#FF8A80`

## Typography
Plus Jakarta Sans is utilized across the system to supply modern geometric clarity with friendly rounded apertures matching the mint aesthetic.

- **Headlines & Titles**: Medium (`500`) to Semi-Bold (`600`) ensure clarity without aggressive weight.
- **Body Content**: Set strictly at regular `16px` (`body-lg`) with a `24px` line height for chat messages, long descriptions, and conversational reading comfort.
- **Captions & Metadata**: Scaled to `12px` (`caption`) for message timestamps, author chips, and helper microcopy.

## Layout & Spacing
The layout adheres to a focused, responsive conversational column. On wide canvases, primary chat threads and workspaces center inside a constrained container (max 768px to 960px) to maintain comfortable line lengths and visual pacing. 

- **Grid & Gutters**: Uses an 8pt base spacing scale. Gutters are `1rem` (16px) on desktop and `0.75rem` (12px) on mobile viewports.
- **Canvas Margins**: `1.5rem` (24px) for tablet/desktop views, scaling down to `1rem` (16px) along viewport perimeters on mobile devices.
- **Chat Density**: Turn-by-turn vertical spacing is kept at `space-md` (16px), grouping rapid sequential messages with `space-xs` (4px).

## Elevation & Depth
Elevation is subtle and delicate, avoiding harsh dropped shadows in favor of soft ambient tones and delicate boundary borders.

- **Surfaces**: Tonal shifts indicate layer hierarchy (`#F7FAF9` canvas into `#FFFFFF` panels).
- **Subtle Ambient Shadows**: Used sparingly on floating actions, popovers, and elevated cards:
  - `box-shadow: 0 2px 8px -2px rgba(10, 127, 99, 0.06), 0 1px 4px -1px rgba(20, 32, 28, 0.04);`
- **Dark Mode Elevation**: Eliminates diffuse light shadows entirely; uses `#151D1A` surface elevation with crisp `#2B3A34` micro-borders for layered definition.

## Shapes
The shape language features distinct, purpose-driven radii designed to differentiate conversational roles:

- **Message Bubbles**: Base radius of `18px` (`1.125rem`). To signal sender origin, the anchor corner nearest to the sender defaults to an abrupt `4px` (`0.25rem`) radius (bottom-right for user, bottom-left for assistant).
- **Input Fields & Search**: Fully pill-shaped at `24px` (`1.5rem`) or 9999px.
- **Cards & Modal Containers**: `16px` (`1rem`) border radius.
- **Buttons & Action Pills**: Fully rounded pill shapes (`9999px`).

## Components

### Chat Message Bubbles
- **User Bubble**: Background `#0A7F63`, text `#FFFFFF`. Corner radii: `18px 18px 4px 18px`. Padding: `12px 16px`.
- **Assistant Bubble**: Background `#E9F1EE` (Light) / `#1F2A26` (Dark), text `#14201C` (Light) / `#E3ECE8` (Dark). Corner radii: `18px 18px 18px 4px`. Padding: `12px 16px`.
- **Timestamps**: `12px` font size (`caption`), aligned to secondary text color, floating at `4px` offset outside or below bubbles.

### Text Fields & Chat Input Bar
- Height: `48px` to `52px`.
- Pill-shaped (`roundedness: 24px`).
- Background: Surface (`#FFFFFF` in light, `#151D1A` in dark).
- Border: `1px solid #D3DED9` (Light) / `1px solid #2B3A34` (Dark). Focus state transitions to `1.5px solid #0A7F63` without noisy outer rings.
- Trailing send button is nested within the pill bounds with identical circular rounding.

### Buttons
- **Primary Button**: Pill-shaped (`9999px`), background `#0A7F63`, text `#FFFFFF`, horizontal padding `24px`, vertical padding `12px`. Hover state: darkened by 8%.
- **Secondary / Ghost Button**: Pill-shaped, background `transparent`, text `#0A7F63`, border `1px solid #D3DED9`.
- **Icon Actions**: Circular 40x40px interactive bounds with soft hover fill (`#E9F1EE`).

### Cards & Group Panels
- Radius: `16px`.
- Background: `#FFFFFF` (Light), `#151D1A` (Dark).
- Border: `1px solid #D3DED9` (Light), `1px solid #2B3A34` (Dark).
- Padding: `20px` to `24px`.

### Chips & Suggestion Prompts
- Fully pill-shaped.
- Background: `#E9F1EE` (Light) / `#1F2A26` (Dark).
- Border: `1px solid #D3DED9` / `#2B3A34`.
- Text: `14px` Medium (`label-md`), color `#14201C` (Light) / `#E3ECE8` (Dark).