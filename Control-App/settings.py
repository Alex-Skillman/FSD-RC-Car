import pygame
import pygame._sdl2.controller as controller

WIDTH, HEIGHT = 1280, 800

Buttons = {
'''Save all the possible buttons so I can save the status when I need it'''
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

Axes = {
'''Save all the possible axes so I can save the status when I need it'''
    "Left_X":pygame.CONTROLLER_AXIS_LEFTX,
    "LEFT_Y":pygame.CONTROLLER_AXIS_LEFTY,
    
    "Right_X":pygame.CONTROLLER_AXIS_RIGHTX,
    "Right_Y":pygame.CONTROLLER_AXIS_RIGHTY,
}

Triggers = {
'''Save all the possible triggers so I can save the status when I need it'''
    "Trigger_Left":pygame.CONTROLLER_AXIS_TRIGGERLEFT,
    "Trigger_RIGHT":pygame.CONTROLLER_AXIS_TRIGGERRIGHT,
}

Padals = {
    "R4":16,
    "L4":17,
    "R5":18,
    "L5":19,
}