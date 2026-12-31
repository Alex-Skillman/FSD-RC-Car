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
            self.gamepad = controller.Controller(0)
            print(f"Connected to {self.gamepad.name}")
            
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
        '''Changes the gamepad to none if the active gamepad is removed'''
        if event.type == pygame.CONTROLLERDEVICEREMOVED and self.gamepad and not self.gamepad.attached():
            self.gamepad = None
            
            # Set everything to 0 to avoid controls being sent when not pressed
            self.buttons_state = {}
            self.axes_state = {}
            self.triggers_state = {}
            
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
                self.axes_state[name] = max(-1, self.gamepad.get_axis(a) / 32767) # 32767 is the normalize the value to -1,1
       
    def get_pressed_triggers(self):
        '''Gets only the axes on the gamepad, does not get the buttons or triggers'''
        
        self.triggers_state = {} # Wipe the state to zero before we read it
        
        # Build a new dictionary with the current key values
        for name, a in settings.Triggers.items():
            self.triggers_state[name] = self.gamepad.get_axis(a) / 32767 # 32767 is the normalize the value to -1,1
                     
    def handle_event(self, event):
        '''Deals with new and removed controllers, must go inside event loop'''
        self.check_for_new_controller(event)
        self.check_for_removed_controller(event)
        
    def update(self):
        '''Reads all the controls, call once per frame after the event loop'''
        # Get all controls from the keypad if a gamepad is connected
        if self.gamepad:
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
            
    def update(self):
            '''Reads all the controls, call once per frame after the event loop'''
            super().update()
            if self.gamepad:
                self.get_pressed_padals()
            else:
                self.padal_state = {}

class keyboard():
    def __init__(self):
        # Same names as the controller classes so either one can be used to drive
        self.buttons_state = {}
        self.axes_state = {}
        self.triggers_state = {}

    def update(self):
        '''Reads all the keys, call once per frame after the event loop'''
        keys = pygame.key.get_pressed()

        for name, (negative, positive) in settings.Keyboard_Axes.items():
            self.axes_state[name] = keys[positive] - keys[negative] # Gives -1, 0, or 1

        for name, key in settings.Keyboard_Triggers.items():
            self.triggers_state[name] = int(keys[key])

        for name in settings.Buttons:
            key = settings.Keyboard_Buttons.get(name) # None if no key is set for it
            self.buttons_state[name] = keys[key] if key is not None else False
