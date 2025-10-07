"""
game.py
--------
This module implements the core slot machine logic as well as an
optional graphical front‑end using pygame. The front‑end displays
three reels containing various symbols. Pressing the space bar or
clicking triggers a spin; the reels cycle through symbols for a few
seconds before stopping sequentially. If all three reels land on the
same symbol, the player wins.

The module also exposes a `perform_spin()` function which can be
invoked programmatically (e.g. by a server) to perform a spin without
rendering graphics. This function returns both the symbols landed and
whether the spin was a win.
"""

from __future__ import annotations

import os
import random
import sys
from typing import List, Tuple

# Only import pygame when necessary. Pygame might not be available in
# all environments; importing it lazily prevents ImportError during
# server operations that do not need the graphical interface.


SYMBOLS: List[str] = ["CHERRY", "LEMON", "BELL", "STAR", "DIAMOND", "SEVEN"]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
BACKGROUND_IMAGE = os.path.join(ASSETS_DIR, "background.png")
SPIN_SOUND_PATH = os.path.join(ASSETS_DIR, "spin.wav")
WIN_SOUND_PATH = os.path.join(ASSETS_DIR, "win.wav")
LOSE_SOUND_PATH = os.path.join(ASSETS_DIR, "lose.wav")


def perform_spin() -> Tuple[List[str], bool]:
    """Perform a single slot spin.

    The function randomly selects a symbol for each of the three reels.
    It does not play any sounds or draw to the screen. Instead it
    returns the list of symbols and a boolean indicating whether all
    symbols match.

    Returns:
        A tuple containing a list of three symbols (strings) and a
        boolean flag: True if all three symbols are the same, else
        False.
    """
    results = [random.choice(SYMBOLS) for _ in range(3)]
    is_win = results.count(results[0]) == len(results)
    return results, is_win


def run_game() -> None:
    """Launch the graphical slot machine using pygame.

    This function will initialise pygame, load the background image and
    sound effects, and present the game window. The player can press
    the space bar or click the mouse to spin the reels. Messages are
    displayed on the screen indicating whether the spin resulted in a
    win or not. The game runs until the player closes the window or
    presses escape.
    """
    # Import pygame lazily here to avoid unnecessary dependency when
    # this module is imported by the server or other modules.
    try:
        import pygame  # type: ignore
    except ImportError as e:
        raise ImportError(
            "pygame is required for the graphical interface."
        ) from e

    # Set up pygame and mixer. Mixer initialisation may fail if no
    # audio device is available; in that case, disable sound.
    pygame.init()
    sound_available = True
    try:
        pygame.mixer.init()
    except pygame.error:
        sound_available = False

    # Set up window
    screen_width, screen_height = 800, 600
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Funhouse Casino")

    # Load background image
    background = None
    if os.path.isfile(BACKGROUND_IMAGE):
        try:
            bg_image = pygame.image.load(BACKGROUND_IMAGE).convert()
            background = pygame.transform.scale(bg_image, (screen_width, screen_height))
        except pygame.error:
            background = None

    # Load sounds if possible
    spin_sound = None
    win_sound = None
    lose_sound = None
    if sound_available:
        def load_snd(path: str):
            try:
                return pygame.mixer.Sound(path)
            except pygame.error:
                return None
        spin_sound = load_snd(SPIN_SOUND_PATH)
        win_sound = load_snd(WIN_SOUND_PATH)
        lose_sound = load_snd(LOSE_SOUND_PATH)

    # Fonts
    symbol_font = pygame.font.SysFont("Arial", 32, bold=True)
    message_font = pygame.font.SysFont("Arial", 28, bold=True)

    # Reel positions and sizes
    reel_width = 150
    reel_height = 150
    spacing = 30
    total_width = 3 * reel_width + 2 * spacing
    start_x = (screen_width - total_width) // 2
    y_pos = (screen_height - reel_height) // 2

    # Prepare surfaces for reels. Each reel will draw its current symbol
    reel_rects = [
        pygame.Rect(start_x + i * (reel_width + spacing), y_pos, reel_width, reel_height)
        for i in range(3)
    ]
    # Current indices for each reel
    reel_indices = [0, 0, 0]

    # Helper to draw reels
    def draw_reel(idx: int):
        rect = reel_rects[idx]
        symbol = SYMBOLS[reel_indices[idx]]
        # Choose background colour based on symbol name for variety
        colour_map = {
            "CHERRY": (255, 0, 0),
            "LEMON": (255, 215, 0),
            "BELL": (255, 255, 255),
            "STAR": (173, 216, 230),
            "DIAMOND": (0, 255, 255),
            "SEVEN": (255, 105, 180),
        }
        colour = colour_map.get(symbol, (50, 50, 50))
        # Reel surface
        reel_surf = pygame.Surface((reel_width, reel_height))
        reel_surf.fill(colour)
        pygame.draw.rect(reel_surf, (255, 255, 255), reel_surf.get_rect(), 3)
        # Render symbol text
        text_surf = symbol_font.render(symbol, True, (0, 0, 0))
        text_rect = text_surf.get_rect(center=(reel_width // 2, reel_height // 2))
        reel_surf.blit(text_surf, text_rect)
        screen.blit(reel_surf, rect.topleft)

    clock = pygame.time.Clock()
    spinning = False
    spin_start_time = 0.0
    stop_times = [0.0, 0.0, 0.0]
    result_message = ""
    message_time = 0.0

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        current_time = pygame.time.get_ticks() / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE) or (
                event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
            ):
                if not spinning:
                    spinning = True
                    spin_start_time = current_time
                    stop_times = [
                        spin_start_time + 1.5,
                        spin_start_time + 2.2,
                        spin_start_time + 2.9,
                    ]
                    result_message = ""
                    if spin_sound:
                        spin_sound.play(-1)

        # Update reel indices while spinning
        if spinning:
            for i in range(3):
                if current_time < stop_times[i]:
                    # Advance symbol
                    reel_indices[i] = (reel_indices[i] + 1) % len(SYMBOLS)
            # When the last reel has stopped
            if current_time >= stop_times[-1]:
                spinning = False
                if spin_sound:
                    spin_sound.stop()
                landed_symbols = [SYMBOLS[idx] for idx in reel_indices]
                is_win = landed_symbols.count(landed_symbols[0]) == len(landed_symbols)
                if is_win:
                    result_message = "Jackpot! You win!"
                    if win_sound:
                        win_sound.play()
                else:
                    result_message = "No match. Try again!"
                    if lose_sound:
                        lose_sound.play()
                message_time = current_time

        # Draw everything
        if background:
            screen.blit(background, (0, 0))
        else:
            screen.fill((0, 0, 128))

        # Draw reels
        for i in range(3):
            draw_reel(i)

        # Instruction
        instruction = message_font.render("Press SPACE or click to spin", True, (255, 255, 255))
        instr_rect = instruction.get_rect(center=(screen_width // 2, y_pos - 40))
        screen.blit(instruction, instr_rect)

        # Display result message for a few seconds after spin
        if result_message and current_time - message_time < 3.0:
            msg_surf = message_font.render(result_message, True, (255, 255, 0))
            msg_rect = msg_surf.get_rect(center=(screen_width // 2, y_pos + reel_height + 60))
            screen.blit(msg_surf, msg_rect)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    # If run directly, launch the graphical game. If imported, other
    # modules may call perform_spin() instead.
    run_game()