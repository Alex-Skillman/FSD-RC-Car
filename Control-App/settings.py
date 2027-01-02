import pygame
import pygame._sdl2.controller as controller

WIDTH, HEIGHT = 1280, 800

FPS = 60

# Save all the possible buttons so I can save the status when I need it
Buttons = {
    "A":pygame.CONTROLLER_BUTTON_A,
    "B":pygame.CONTROLLER_BUTTON_B,
    "Y":pygame.CONTROLLER_BUTTON_Y,
    "X":pygame.CONTROLLER_BUTTON_X,
    
    "DPAD_Down":pygame.CONTROLLER_BUTTON_DPAD_DOWN,
    "DPAD_Right":pygame.CONTROLLER_BUTTON_DPAD_RIGHT,
    "DPAD_Up":pygame.CONTROLLER_BUTTON_DPAD_UP,
    "DPAD_Left":pygame.CONTROLLER_BUTTON_DPAD_LEFT,
    
    "Left_Bumper":pygame.CONTROLLER_BUTTON_LEFTSHOULDER,
    "Right_Bumper":pygame.CONTROLLER_BUTTON_RIGHTSHOULDER,

    "Left_Stick_Button":pygame.CONTROLLER_BUTTON_LEFTSTICK,
    "Right_Stick_Button":pygame.CONTROLLER_BUTTON_RIGHTSTICK,

    "Start":pygame.CONTROLLER_BUTTON_START,
    "Back":pygame.CONTROLLER_BUTTON_BACK,
}

# Save all the possible axes so I can save the status when I need it
Axes = {
    "Left_X":pygame.CONTROLLER_AXIS_LEFTX,
    "Left_Y":pygame.CONTROLLER_AXIS_LEFTY,
    
    "Right_X":pygame.CONTROLLER_AXIS_RIGHTX,
    "Right_Y":pygame.CONTROLLER_AXIS_RIGHTY,
}

# Save all the possible triggers so I can save the status when I need it
Triggers = {
    "Trigger_Left":pygame.CONTROLLER_AXIS_TRIGGERLEFT,
    "Trigger_Right":pygame.CONTROLLER_AXIS_TRIGGERRIGHT,
}

Padals = {
    "R4":16,
    "L4":17,
    "R5":18,
    "L5":19,
}

# Each axis has two keys: (key for -1, key for +1)
Keyboard_Axes = {
    "Left_X":(pygame.K_a, pygame.K_d),
    "Left_Y":(pygame.K_w, pygame.K_s), # Up is negative, same as a real stick

    "Right_X":(pygame.K_LEFT, pygame.K_RIGHT),
    "Right_Y":(pygame.K_UP, pygame.K_DOWN),
}

Keyboard_Triggers = {
    "Trigger_Left":pygame.K_q,
    "Trigger_Right":pygame.K_e,
}

# Any button not listed here just reads as not pressed
Keyboard_Buttons = {
    "Start":pygame.K_RETURN,
    "Back":pygame.K_BACKSPACE,
}

E_STOP_KEY = pygame.K_SPACE # Always read, even when a controller is driving

E_STOP_BUTTON = pygame.CONTROLLER_BUTTON_A