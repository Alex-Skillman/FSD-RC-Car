import pygame

class Button():
    def __init__(self, set_width, set_height, set_coordinates, set_inside_color, set_border_color, set_text, set_symbol, set_radius=10, border_thickness=3):
        
        # Where the button goes
        self.coordinates = set_coordinates
        
        # Set the dimensions of the button
        self.width = set_width 
        self.height = set_height
        self.corner_radius = set_radius
        self.border = border_thickness

        # Colors
        self.interior_color = set_inside_color
        if self.border:
            self.border_color = set_border_color
        
        # This goes inside the button
        self.text = set_text
        self.symbol = set_symbol
        self.font = pygame.font.Font(None, self.height // 2) # None = pygame's default font, size is half the button height

    
    def draw(self, surface):
        # Creates the interior rect
        pygame.draw.rect(surface,
                         self.interior_color, 
                         (self.coordinates, (self.width,self.height)), # Creates a rect
                         0, # Sets it to be a filled rect and not a border
                         self.corner_radius,
                        )

        if self.border: # Only creates a rect for the border if needed
            pygame.draw.rect(surface,
                             self.border_color,
                             (self.coordinates, (self.width, self.height)),
                             self.border,
                             self.corner_radius,
                             )
        if self.text:
            button_rect = pygame.Rect(self.coordinates, (self.width, self.height))
            label = self.font.render(self.text, True, (255, 255, 255)) # True = smooth edges
            label = label.subsurface(label.get_bounding_rect()) # Crop off the empty space around the letters
            label_rect = label.get_rect(center=button_rect.center)
            surface.blit(label, label_rect)
