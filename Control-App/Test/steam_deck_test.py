'''
Shows every Steam Deck control live on screen so they can be checked by hand.

Run from the Control-App folder:  python Test/steam_deck_test.py
Quit: close the window, press Escape, or hold Start + Back for 1 second

Grey = not pressed yet, Green = pressed now, Blue = has worked at least once
'''
import os
import sys
from pathlib import Path

# Lets this file import control.py and settings.py from the folder above
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import control

ON_DECK = control.is_steam_deck()
if ON_DECK:
    os.environ["SDL_JOYSTICK_HIDAPI_STEAMDECK"] = "1" # Must be set before pygame.init()

import pygame
import pygame._sdl2.controller as controller
import settings

GREY, GREEN, BLUE, WHITE = (70, 70, 70), (0, 170, 70), (40, 90, 170), (255, 255, 255)
MOVED = 0.5 # How far a stick or trigger must move to count as working
QUIT_HOLD_MS = 1000

pygame.init()
controller.init()
screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("Steam Deck Control Test")
font = pygame.font.Font(None, 30)
clock = pygame.time.Clock()

# Always use the steam deck class so the back padals are shown
gamepad = control.steam_deck()

worked = set() # Names of every control that has worked so far
last_button = "none"
last_key = "none"
quit_held_since = None


def draw_text(text, x, y):
    screen.blit(font.render(text, True, WHITE), (x, y))


def draw_button(name, pressed, x, y):
    color = GREEN if pressed else BLUE if name in worked else GREY
    pygame.draw.rect(screen, color, (x, y, 225, 40), border_radius=6)
    draw_text(name, x + 10, y + 10)


def draw_axis(name, value, x, y):
    '''Draws a bar from the center for -1 to 1'''
    pygame.draw.rect(screen, BLUE if name in worked else GREY, (x, y, 400, 40), border_radius=6)
    width = int(abs(value) * 200)
    pygame.draw.rect(screen, GREEN, (x + 200 - (width if value < 0 else 0), y, width, 40))
    draw_text(f"{name}: {value:+.2f}", x + 10, y + 10)


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            last_key = pygame.key.name(event.key)
            if event.key == pygame.K_ESCAPE:
                running = False
        elif event.type == pygame.CONTROLLERBUTTONDOWN:
            last_button = str(event.button)
            print(f"Button number {event.button}")
        gamepad.handle_event(event)

    gamepad.update()

    buttons = gamepad.buttons_state
    padals = gamepad.padal_state
    axes = {**gamepad.axes_state, **gamepad.triggers_state}

    # Remember everything that has worked
    worked.update(name for name, pressed in {**buttons, **padals}.items() if pressed)
    worked.update(name for name, value in axes.items() if abs(value) > MOVED)

    # Hold Start + Back to quit, because the deck has no keyboard
    if buttons.get("Start") and buttons.get("Back"):
        if quit_held_since is None:
            quit_held_since = pygame.time.get_ticks()
        elif pygame.time.get_ticks() - quit_held_since > QUIT_HOLD_MS:
            running = False
    else:
        quit_held_since = None

    screen.fill((0, 0, 0))

    name = gamepad.gamepad.name if gamepad.gamepad else "NOT CONNECTED"
    draw_text(f"Controller: {name}", 40, 25)
    draw_text(f"Running on Steam Deck: {ON_DECK}", 40, 60)
    draw_text(f"Last button number: {last_button}", 700, 25)
    draw_text(f"Last keyboard key: {last_key}", 700, 60)

    draw_text("Buttons", 40, 115)
    for i, button in enumerate(settings.Buttons):
        draw_button(button, buttons.get(button), 40 + (i % 5) * 240, 145 + (i // 5) * 50)

    draw_text("Back padals", 40, 315)
    for i, padal in enumerate(settings.Padals):
        draw_button(padal, padals.get(padal), 40 + i * 240, 345)

    draw_text("Sticks and triggers", 40, 415)
    for i, axis in enumerate([*settings.Axes, *settings.Triggers]):
        draw_axis(axis, axes.get(axis, 0), 40 + (i % 2) * 440, 445 + (i // 2) * 50)

    total = len(settings.Buttons) + len(settings.Padals) + len(settings.Axes) + len(settings.Triggers)
    draw_text(f"Working: {len(worked)} / {total}", 40, 630)
    draw_text("Hold Start + Back to quit", 40, 665)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()

# Print what never responded so it is easy to see what to fix
missing = [name for group in (settings.Buttons, settings.Padals, settings.Axes, settings.Triggers)
           for name in group if name not in worked]
print("Never responded:", ", ".join(missing) if missing else "nothing, everything works!")
