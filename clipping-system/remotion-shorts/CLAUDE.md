# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview
`remotion-shorts` is a Remotion project designed to create high-impact vertical short-form videos (1080x1920) from source clips. It leverages React and Tailwind CSS to implement dynamic animations, captions, and visual effects.

## Commands

### Development
- **Install Dependencies**: `npm i`
- **Start Studio (Preview)**: `npm run dev`
- **Lint Code**: `npm run lint` (runs `eslint src && tsc`)

### Rendering
- **Render Video**: `npx remotion render`
- **Upgrade Remotion**: `npm run upgrade`

## Architecture

### Core Structure
- **`remotion.config.ts`**: Global configuration for the Remotion CLI, including Rspack enabling and Tailwind v4 integration.
- **`src/Root.tsx`**: The entry point for Remotion compositions. Defines the available videos, their dimensions (1080x1920), FPS (30), and duration.
- **`src/Composition.tsx`**: Template/Example composition file.
- **`src/ClipXXX.tsx`**: Individual clip components (e.g., `Clip001.tsx`). These contain the visual logic for a specific short, including:
  - **Visual Effects**: Use of `interpolate` for zooms and opacity transitions.
  - **Dynamic Captions**: Data-driven captioning with frame-based triggers and "pop" animations.
  - **Asset Handling**: Integration with `@remotion/media` for video source playback and `staticFile` for local assets.

### Styling
- **Tailwind CSS v4**: Integrated via `@remotion/tailwind-v4`.
- **Visual Style**: High-contrast, uppercase typography (Arial Black), bright colors for emphasis, and aggressive scaling/movement to maintain viewer retention.
