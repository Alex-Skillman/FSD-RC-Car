import os
import control

ON_DECK = control.is_steam_deck() #Check if the app is running on steam deck
if ON_DECK:
    os.environ["SDL_JOYSTICK_HIDAPI_STEAMDECK"] = "1" # Allows pygame to use the HIDAPI so we can see the back padals
 
import pygame
import pygame._sdl2.controller as controller
from ui import Button
import settings

pygame.init()
controller.init()

# Use the steam deck class on the deck so the back padals are read too
gamepad = control.steam_deck() if ON_DECK else control.generic_controller()
keys_input = control.keyboard()

# Setup the display window
display_surface = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("RC Controller")

clock = pygame.time.Clock()
running = True
e_stop = False # Stays True after an emergency stop until Start is pressed

# Main game loop
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        gamepad.handle_event(event)

    # Read all the controls once per frame
    gamepad.update()
    keys_input.update()

    # The keyboard only drives when no controller is connected
    active = gamepad if gamepad.gamepad else keys_input

    # Works no matter what is driving. TODO: send zero throttle when this is True
    keyboard_e_stop = pygame.key.get_pressed()[settings.E_STOP_KEY]
    gamepad_e_stop = bool(gamepad.gamepad and gamepad.gamepad.get_button(settings.E_STOP_BUTTON)) # False if no controller is connected

    if keyboard_e_stop or gamepad_e_stop:
        e_stop = True
    elif active.buttons_state["Start"]: # Can't be cleared while a stop button is still held
        e_stop = False

    # Wipe the display before drawing
    display_surface.fill((0,0,0))

    # PUT UI DRAWING HERE

    pygame.display.flip() # Update the whole display at once
    
    clock.tick(settings.FPS)
    
pygame.quit()