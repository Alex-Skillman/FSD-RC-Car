import pygame
import pygame._sdl2.controller as controller
import settings
from pathlib import Path

def is_steam_deck() -> bool:
    try:
        model = Path("/sys/class/dmi/id/product_name").read_text().strip()
    except OSError:
        return False
    return model in ("Jupiter", "Galileo")

class generic_controller():
    def __init__(self):
        # Initalize first controller if available
        self.gamepad = None # Prevents errors if no controller is plugged in yet
        
        if controller.get_count() > 0:
            gamepad = controller.Controller(0)
            print(f"Connected to {gamepad.name}")
            
        # Initalize all read controls on the gamepad
        self.buttons_state = {}
        self.triggers_state = {}
        self.axes_state = {}
    
    def check_for_new_controller(self, event):
        '''Swaps gamepad to the brand new connected gamepad if one is added'''
        if event.type == pygame.CONTROLLERDEVICEADDED:
            self.gamepad = controller.Controller(event.device_index)
            print(f"Connected to {self.gamepad.name}")
    
    def check_for_removed_controller(self, event):
        '''Changes the gamepad to none if a gamepad is removed'''
        if event.type == pygame.CONTROLLERDEVICEREMOVED:
            self.gamepad = None
            print(f"Controller Disconnected")
            
    def get_pressed_buttons(self):
        '''Gets only the keys on the gamepad, does not get the axes or triggers'''
        
        self.buttons_state = {} # Wipe the state to zero before we read it
        
        # Build a new dictionary with the current key values
        for name, b in settings.Buttons.items():
            self.buttons_state[name] = self.gamepad.get_button(b)
    
    def get_pressed_axes(self):
            '''Gets only the axes on the gamepad, does not get the buttons or triggers'''
            
            self.axes_state = {} # Wipe the state to zero before we read it
            
            # Build a new dictionary with the current key values
            for name, a in settings.Axes.items():
                self.axes_state[name] = self.gamepad.get_axis(a) / 32767 # 32767 is the normalize the value to -1,1
       
    def get_pressed_triggers(self):
        '''Gets only the axes on the gamepad, does not get the buttons or triggers'''
        
        self.triggers_state = {} # Wipe the state to zero before we read it
        
        # Build a new dictionary with the current key values
        for name, a in settings.Triggers.items():
            self.triggers_state[name] = self.gamepad.get_axis(a) / 32767 # 32767 is the normalize the value to -1,1
                     
    def update(self, event):
        '''Updates the controller and deals with new and removed controllers, must go inside event loop'''
        self.check_for_new_controller(event)
        self.check_for_removed_controller(event)
        
        # Get all controls from the keypad
        self.get_pressed_buttons()
        self.get_pressed_axes()
        self.get_pressed_triggers()
        
class steam_deck(generic_controller):
    def __init__(self):
        super().__init__()
        
        # Also initalize the back padals
        self.padal_state = {}
    
    def get_pressed_padals(self):
        '''Gets only the keys on the gamepad, does not get the axes or triggers'''
                
        self.padal_state = {} # Wipe the state to zero before we read it
        
        # Build a new dictionary with the current key values
        for name, b in settings.Padals.items():
            self.padal_state[name] = self.gamepad.get_button(b)