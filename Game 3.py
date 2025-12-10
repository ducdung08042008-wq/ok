import pygame
import random
import sys
import time

# --- Basic Configuration ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
CAPTION = "Pattern Recall: Memorize the Color Sequence"

# Color Palette
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)

# Define Color Blocks (Light and Dark)
RED_L = (255, 0, 0)      
RED_D = (150, 0, 0)      
GREEN_L = (0, 255, 0)
GREEN_D = (0, 150, 0)
BLUE_L = (0, 0, 255)
BLUE_D = (0, 0, 150)
YELLOW_L = (255, 255, 0)
YELLOW_D = (150, 150, 0)

COLORS_MAP = {
    'R': {'default': RED_D, 'light': RED_L, 'rect': pygame.Rect(200, 150, 200, 200)},
    'G': {'default': GREEN_D, 'light': GREEN_L, 'rect': pygame.Rect(400, 150, 200, 200)},
    'B': {'default': BLUE_D, 'light': BLUE_L, 'rect': pygame.Rect(200, 350, 200, 200)},
    'Y': {'default': YELLOW_D, 'light': YELLOW_L, 'rect': pygame.Rect(400, 350, 200, 200)},
}
COLOR_KEYS = list(COLORS_MAP.keys())

# --- Pygame & Font Initialization ---
pygame.init()
pygame.font.init()
pygame.mixer.init()

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(CAPTION)
clock = pygame.time.Clock()

# --- Font Handling (Using default Pygame font for Latin characters) ---
font_title = pygame.font.Font(None, 74)
font_instruction = pygame.font.Font(None, 30)
font_feedback = pygame.font.Font(None, 40)
font_level = pygame.font.Font(None, 50)

# --- Load Game Over Sound ---
GAME_OVER_SOUND = None
try:
    # Use your local path or a valid file name
    GAME_OVER_SOUND = pygame.mixer.Sound(r"c:\Users\HBC\Downloads\TikVid.io_7438192000916081936.mp3") 
except pygame.error:
    print("WARNING: Could not load game over sound file. Game will run without sound.")
    pass

# --- Game States ---
STATE_MENU = 0
STATE_SHOW_PATTERN = 1 
STATE_WAIT_INPUT = 2   
STATE_GAME_OVER = 3

# --- Main Game Class ---
class PatternRecallGame:
    
    def __init__(self):
        self.state = STATE_MENU
        self.level = 1
        self.pattern = []  
        self.player_input = [] 
        
        self.flash_index = 0
        self.last_flash_time = 0
        self.flash_duration = 500  # How long the color is lit up (ms)
        self.gap_duration = 200   # Pause between flashes (ms)
        self.active_flash = None  
        
        self.feedback = ""
        self.feedback_timer = 0
        
    def set_state(self, new_state):
        """Change game state and handle sound."""
        if self.state != STATE_GAME_OVER and new_state == STATE_GAME_OVER:
            if GAME_OVER_SOUND:
                GAME_OVER_SOUND.play()
        self.state = new_state
        
    def generate_pattern(self):
        """Creates the color sequence for the new level (1 unit longer than the previous level)."""
        if self.level == 1:
            self.pattern = [random.choice(COLOR_KEYS)]
        else:
            self.pattern.append(random.choice(COLOR_KEYS)) 
        
        self.player_input = []
        self.flash_index = 0

    def start_level(self):
        self.generate_pattern()
        self.set_state(STATE_SHOW_PATTERN)
        self.last_flash_time = pygame.time.get_ticks()
        self.active_flash = None
        self.feedback = f"Level {self.level}: Memorize {len(self.pattern)} steps!"
        self.feedback_timer = pygame.time.get_ticks()

    def check_input(self, clicked_key):
        """Checks the player's click."""
        self.player_input.append(clicked_key)
        current_index = len(self.player_input) - 1
        
        # 1. Compare with the pattern
        if self.player_input[current_index] != self.pattern[current_index]:
            # WRONG -> GAME OVER
            self.feedback = f"❌ WRONG! The correct sequence was: {self.pattern}"
            self.set_state(STATE_GAME_OVER)
            return

        # 2. CORRECT (Continue or Level Up)
        if len(self.player_input) == len(self.pattern):
            # ENTIRE SEQUENCE CORRECT -> LEVEL UP
            self.feedback = "✅ PERFECT! Level Up."
            self.feedback_timer = pygame.time.get_ticks()
            self.level += 1
            
            # Go back to show pattern mode after 2 seconds
            self.set_state(STATE_SHOW_PATTERN)
            self.flash_index = 0
            # Wait 2 seconds to display the feedback
            self.last_flash_time = pygame.time.get_ticks() + 2000 
            self.generate_pattern()
        
        else:
            # CORRECT -> Keep waiting for input
            pass

    def restart_game(self):
        """Reset all attributes and go back to the menu."""
        self.__init__()
        if GAME_OVER_SOUND:
            GAME_OVER_SOUND.stop()
        self.set_state(STATE_MENU)

    def handle_input(self, event):
        if self.state == STATE_MENU:
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.start_level()
        
        elif self.state == STATE_WAIT_INPUT:
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                for key, data in COLORS_MAP.items():
                    if data['rect'].collidepoint(pos):
                        # Flash the clicked color block
                        self.active_flash = key 
                        self.last_flash_time = pygame.time.get_ticks()
                        self.check_input(key)
                        break

    def update(self):
        current_time = pygame.time.get_ticks()

        if self.state == STATE_SHOW_PATTERN:
            if self.active_flash:
                # Turn off the light after the flash duration
                if current_time - self.last_flash_time > self.flash_duration:
                    self.active_flash = None
                    self.last_flash_time = current_time

            elif self.flash_index < len(self.pattern):
                # Flash the next block after the gap duration
                if current_time - self.last_flash_time > self.gap_duration:
                    next_key = self.pattern[self.flash_index]
                    self.active_flash = next_key
                    self.last_flash_time = current_time
                    self.flash_index += 1
            
            elif current_time - self.last_flash_time > self.gap_duration:
                # The entire sequence has flashed
                self.set_state(STATE_WAIT_INPUT)
                self.player_input = [] # Reset input
                self.feedback = "YOUR TURN!"
                self.feedback_timer = pygame.time.get_ticks()

    # --- DRAW FUNCTIONS ---
    def draw_text_center(self, surface, text, font, color, y_offset=0):
        text_surf = font.render(text, True, color)
        text_rect = text_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + y_offset))
        surface.blit(text_surf, text_rect)

    def draw_game_grid(self, surface):
        for key, data in COLORS_MAP.items():
            color = data['light'] if self.active_flash == key else data['default']
            pygame.draw.rect(surface, color, data['rect'], border_radius=10)
            pygame.draw.rect(surface, BLACK, data['rect'], 5, border_radius=10) # Border

    def draw_menu(self, surface):
        self.draw_text_center(surface, CAPTION, font_title, BLACK, -180)
        self.draw_text_center(surface, "Rules:", font_instruction, BLACK, -80)
        
        rule_1 = font_instruction.render("Memorize the flashing color sequence.", True, BLACK)
        rule_2 = font_instruction.render("Repeat the correct order by clicking the blocks.", True, BLACK)
        instruction_start = font_instruction.render("Click to START", True, (255, 140, 0))
        
        surface.blit(rule_1, rule_1.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20)))
        surface.blit(rule_2, rule_2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30)))
        self.draw_text_center(surface, "Note: The sequence gets one step longer each level!", font_instruction, BLACK, 80)
        surface.blit(instruction_start, instruction_start.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 160)))

    def draw_game_over(self, surface):
        self.draw_text_center(surface, "GAME OVER!", font_title, RED_L, -100)
        # Sequence length achieved = current sequence length - 1 (because the current sequence was the one failed)
        self.draw_text_center(surface, f"SEQUENCE LENGTH ACHIEVED: {len(self.pattern) - 1}", font_instruction, BLACK, 0)
        self.draw_text_center(surface, "Press SPACE to replay", font_instruction, BLUE_L, 100)

    def draw_playing(self, surface):
        self.draw_game_grid(surface)

        level_text = font_level.render(f"Level {self.level}", True, BLACK)
        surface.blit(level_text, (SCREEN_WIDTH // 2 - 50, 50))

        # Feedback (e.g., PERFECT! Level Up.)
        if pygame.time.get_ticks() - self.feedback_timer < 2000:
            color = GREEN_L if "PERFECT" in self.feedback else BLACK
            feedback_surf = font_feedback.render(self.feedback, True, color)
            surface.blit(feedback_surf, feedback_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50)))

        status = ""
        if self.state == STATE_SHOW_PATTERN:
            status = "MEMORIZE!"
        elif self.state == STATE_WAIT_INPUT:
            status = f"CLICKS: {len(self.player_input)}/{len(self.pattern)}"

        status_surf = font_instruction.render(status, True, BLACK)
        surface.blit(status_surf, status_surf.get_rect(center=(SCREEN_WIDTH // 2, 100)))

    def draw(self, surface):
        surface.fill(GRAY)
        
        if self.state == STATE_MENU:
            self.draw_menu(surface)
        elif self.state in [STATE_SHOW_PATTERN, STATE_WAIT_INPUT]:
            self.draw_playing(surface)
        elif self.state == STATE_GAME_OVER:
            self.draw_game_over(surface)
            
        pygame.display.flip()

# --- Main Game Loop ---
def main():
    game = PatternRecallGame()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # Handle Game Over input
            if game.state == STATE_GAME_OVER and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                game.restart_game()
            
            game.handle_input(event)

        game.update()
        game.draw(screen)
        
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()