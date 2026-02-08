import argparse
import math
import random
import sys
from array import array


def next_generation(grid):
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    new_grid = [[0] * cols for _ in range(rows)]

    for r in range(rows):
        for c in range(cols):
            neighbors = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    nr = (r + dr) % rows
                    nc = (c + dc) % cols
                    neighbors += grid[nr][nc]

            if grid[r][c] == 1 and neighbors in (2, 3):
                new_grid[r][c] = 1
            elif grid[r][c] == 0 and neighbors == 3:
                new_grid[r][c] = 1

    return new_grid


def random_grid(rows, cols, alive_probability=0.28):
    return [
        [1 if random.random() < alive_probability else 0 for _ in range(cols)]
        for _ in range(rows)
    ]


def count_births(previous, current):
    births = 0
    for r in range(len(previous)):
        for c in range(len(previous[0])):
            if previous[r][c] == 0 and current[r][c] == 1:
                births += 1
    return births


def make_tone(freq_hz=440.0, duration_ms=70, volume=0.15, sample_rate=22050):
    total_samples = int(sample_rate * duration_ms / 1000)
    amplitude = int(32767 * max(0.0, min(volume, 1.0)))
    wave = array("h")

    for i in range(total_samples):
        sample = int(amplitude * math.sin(2.0 * math.pi * freq_hz * i / sample_rate))
        wave.append(sample)

    return wave.tobytes()


def run_pygame(rows, cols, cell_size, fps, enable_sound=True):
    import pygame

    if enable_sound:
        pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    width = cols * cell_size
    height = rows * cell_size
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Conway's Game of Life")
    clock = pygame.time.Clock()

    bg = (20, 20, 20)
    alive = (0, 220, 120)
    grid_line = (45, 45, 45)

    grid = random_grid(rows, cols)
    running = True
    paused = False
    sound_on = enable_sound
    audio_ready = False
    birth_channel = None
    birth_sound = None
    toggle_sound = None
    reshuffle_sound = None

    if enable_sound:
        try:
            pygame.mixer.init()
            birth_channel = pygame.mixer.Channel(0)
            ui_channel = pygame.mixer.Channel(1)
            birth_sound = pygame.mixer.Sound(buffer=make_tone(420.0, duration_ms=55, volume=0.11))
            toggle_sound = pygame.mixer.Sound(buffer=make_tone(820.0, duration_ms=45, volume=0.18))
            reshuffle_sound = pygame.mixer.Sound(buffer=make_tone(520.0, duration_ms=85, volume=0.17))
            audio_ready = True
        except Exception:
            audio_ready = False
            sound_on = False

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                    if audio_ready and sound_on:
                        ui_channel.play(toggle_sound)
                elif event.key == pygame.K_r:
                    grid = random_grid(rows, cols)
                    if audio_ready and sound_on:
                        ui_channel.play(reshuffle_sound)
                elif event.key == pygame.K_m:
                    sound_on = not sound_on
                    if audio_ready and sound_on:
                        ui_channel.play(toggle_sound)
                elif event.key == pygame.K_ESCAPE:
                    running = False

        if not paused:
            next_grid = next_generation(grid)
            births = count_births(grid, next_grid)
            grid = next_grid
            if audio_ready and sound_on and births > 0 and not birth_channel.get_busy():
                density = births / (rows * cols)
                birth_sound.set_volume(min(0.28, 0.06 + density * 6.0))
                birth_channel.play(birth_sound)

        screen.fill(bg)
        for r in range(rows):
            for c in range(cols):
                if grid[r][c]:
                    pygame.draw.rect(
                        screen,
                        alive,
                        (c * cell_size, r * cell_size, cell_size, cell_size),
                    )

        for x in range(0, width, cell_size):
            pygame.draw.line(screen, grid_line, (x, 0), (x, height), 1)
        for y in range(0, height, cell_size):
            pygame.draw.line(screen, grid_line, (0, y), (width, y), 1)

        pygame.display.flip()
        clock.tick(fps)

    if audio_ready:
        pygame.mixer.quit()
    pygame.quit()


def run_matplotlib(rows, cols, interval_ms):
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.animation import FuncAnimation

    grid = np.array(random_grid(rows, cols), dtype=int)

    fig, ax = plt.subplots()
    image = ax.imshow(grid, cmap="binary", interpolation="nearest")
    ax.set_title("Conway's Game of Life (close window to quit)")
    ax.set_xticks([])
    ax.set_yticks([])

    def update(_frame):
        nonlocal grid
        grid = np.array(next_generation(grid.tolist()), dtype=int)
        image.set_data(grid)
        return (image,)

    FuncAnimation(fig, update, interval=interval_ms, blit=True)
    plt.show()


def main():
    parser = argparse.ArgumentParser(description="Conway's Game of Life simulation")
    parser.add_argument("--rows", type=int, default=80)
    parser.add_argument("--cols", type=int, default=120)
    parser.add_argument("--cell-size", type=int, default=8)
    parser.add_argument("--fps", type=int, default=15)
    parser.add_argument("--no-sound", action="store_true", help="Disable sound in pygame mode")
    parser.add_argument("--backend", choices=("auto", "pygame", "matplotlib"), default="auto")
    args = parser.parse_args()

    if args.backend in ("auto", "pygame"):
        try:
            run_pygame(args.rows, args.cols, args.cell_size, args.fps, enable_sound=not args.no_sound)
            return
        except Exception as exc:
            if args.backend == "pygame":
                raise
            print(f"pygame unavailable ({exc}); falling back to matplotlib")

    run_matplotlib(args.rows, args.cols, interval_ms=max(20, int(1000 / max(1, args.fps))))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
