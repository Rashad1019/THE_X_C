# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

THE_X_C is a Conway's Game of Life simulation implemented as a single-file Python application (`game_of_life.py`). It features two visualization backends (pygame for interactive use, matplotlib as fallback) and optional synthesized sound effects.

## Running

```bash
python game_of_life.py
python game_of_life.py --rows 80 --cols 120 --cell-size 8 --fps 15
python game_of_life.py --backend pygame|matplotlib|auto
python game_of_life.py --no-sound
```

## Dependencies

- Python 3.9+
- One of: `pygame` or `matplotlib` + `numpy`

No `requirements.txt` exists. No build step required.

## Testing / Linting

No test suite or linting configuration is set up. There are no test files, pytest/unittest configs, or formatting tools configured.

## Architecture

Everything lives in `game_of_life.py` (single module, ~200 lines):

- **Simulation core**: `next_generation(grid)` applies Game of Life rules with toroidal (wrapping) edges. Grids are plain Python 2D lists of 0/1 ints.
- **Grid init**: `random_grid(rows, cols, alive_probability)` creates a randomized starting state.
- **Birth tracking**: `count_births(previous, current)` counts newly alive cells (drives sound volume).
- **Audio**: `make_tone()` synthesizes sine-wave PCM audio using `array("h")` — no external audio files.
- **Pygame backend** (`run_pygame`): Interactive window with keyboard controls (Space=pause, R=reshuffle, M=mute, Esc=quit). Manages its own mixer channels and sound objects.
- **Matplotlib backend** (`run_matplotlib`): Non-interactive `FuncAnimation` fallback when pygame is unavailable.
- **`main()`**: argparse CLI entry point. In `auto` mode, tries pygame first and falls back to matplotlib on failure.
