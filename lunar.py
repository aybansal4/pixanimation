# Simple Lunar Lander Game (Procedural Style)
# The goal is to land the rocket on the pad with a low vertical speed.

import pygame
import sys
import math

# --- 1. CONFIGURATION AND INITIALIZATION ---

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH = 800
HEIGHT = 600
DISPLAYSURF = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Procedural Lunar Lander")

# Clock for controlling the frame rate
CLOCK = pygame.time.Clock()
FPS = 60

# --- 2. COLORS AND CONSTANTS ---

# Colors (RGB)
BLACK = (0, 0, 0)
WHITE = (50, 75, 67)
GREEN = (0, 180, 0)
RED = (200, 0, 0)
YELLOW = (255, 200, 0)
LIGHT_BLUE = (173, 216, 230)
GRAY = (50, 50, 50)
DARK_GRAY = (20, 20, 20)

# Physics and Game Constants
GRAVITY = 0.05       # Downward acceleration per frame
THRUST_POWER = 0.2   # Force applied when thrusting
MAX_SAFE_VELOCITY = 1.0 # Max absolute vertical velocity allowed for a safe landing
FUEL_START = 10000
     # Initial fuel amount
ROCKET_SIZE = 20     # Used for drawing size (half-width)

# Landing Pad properties
PAD_Y = HEIGHT - 50
PAD_WIDTH = 100
PAD_X_START = WIDTH // 2 - PAD_WIDTH // 2 # Center the pad

# Font setup
FONT = pygame.font.Font(None, 24)
LARGE_FONT = pygame.font.Font(None, 48)

# --- 3. GAME STATE VARIABLES (No Classes) ---

# Rocket state
rocket_x = 0.0
rocket_y = 0.0
rocket_vx = 0.0
rocket_vy = 0.0

# Game variables
fuel = FUEL_START
game_state = "READY" # States: "READY", "PLAYING", "LANDED", "CRASHED"
game_message = ""

# --- 4. GAME FUNCTIONS ---

def reset_game():
    """Resets all game variables to their initial state."""
    global rocket_x, rocket_y, rocket_vx, rocket_vy, fuel, game_state, game_message
    
    # Initial position (top center)
    rocket_x = WIDTH // -50
    rocket_y = 500
    
    # Initial velocity
    rocket_vx = 0.0
    rocket_vy = 0.0
    
    # Initial fuel and state
    fuel = FUEL_START
    game_state = "PLAYING"
    game_message = ""

def draw_text(surface, text, x, y, font, color=RED):
    """Utility function to draw text on the screen."""
    text_surface = font.render(text, True, color)
    surface.blit(text_surface, (x, y))

def draw_rocket(surface, x, y, size):
    """Draws the rocket using a simple polygon shape."""
    
    # The rocket is a triangle pointing up (nose) with a rectangular base
    
    # Base rectangle (body)
    body_width = size
    body_height = size * 2
    body_rect = (x - body_width // 2, y, body_width, body_height)
    pygame.draw.rect(surface, GRAY, body_rect)
    
    # Nose (triangle)
    nose_points = [
        (x, y),                                  # Top point
        (x - body_width // 2, y + body_height),  # Bottom-left of body
        (x + body_width // 2, y + body_height)   # Bottom-right of body
    ]
    pygame.draw.polygon(surface, WHITE, nose_points)
    
    # Window (small circle)
    window_center_x = x
    window_center_y = y + body_height // 3
    pygame.draw.circle(surface, LIGHT_BLUE, (window_center_x, window_center_y), size // 5)


def draw_landing_pad(surface, x, y, width):
    """Draws the landing pad."""
    # Main platform
    platform_rect = (x, y, width, 5)
    pygame.draw.rect(surface, GREEN, platform_rect)
    
    # Pad supports
    pygame.draw.line(surface, GREEN, (x, y), (x, y + 10), 3)
    pygame.draw.line(surface, GREEN, (x + width, y), (x + width, y + 10), 3)

def draw_fire_plumes(surface, x, y, is_thrusting):
    """Draws small fire plumes when thrust is active."""
    if is_thrusting:
        # Base of the rocket body
        flame_base_y = y + ROCKET_SIZE * 2
        
        # Central plume (Yellow/Orange)
        plume_points = [
            (x - ROCKET_SIZE // 4, flame_base_y),
            (x + ROCKET_SIZE // 4, flame_base_y),
            (x, flame_base_y + 10 + pygame.time.get_ticks() % 5) # Flicker effect
        ]
        pygame.draw.polygon(surface, YELLOW, plume_points)

        # Draw a small red outline for more intensity
        plume_points_red = [
            (x - ROCKET_SIZE // 6, flame_base_y),
            (x + ROCKET_SIZE // 6, flame_base_y),
            (x, flame_base_y + 8 + pygame.time.get_ticks() % 3)
        ]
        pygame.draw.polygon(surface, RED, plume_points_red)


def update_physics(keys_pressed):
    """Applies physics (gravity, thrust) and updates position/velocity."""
    global rocket_x, rocket_y, rocket_vx, rocket_vy, fuel, game_state, game_message
    
    if game_state != "PLAYING":
        return

    # --- 4.1. Handle Input (Thrust) ---
    
    is_thrusting = False
    
    if fuel > 0:
        # Upward (main) thrust
        if keys_pressed[pygame.K_UP]:
            rocket_vy -= THRUST_POWER
            fuel -= 1
            is_thrusting = True

        # Left thrust
        if keys_pressed[pygame.K_LEFT]:
            rocket_vx -= THRUST_POWER * 0.5
            fuel -= 1
        
        # Right thrust
        if keys_pressed[pygame.K_RIGHT]:
            rocket_vx += THRUST_POWER * 0.5
            fuel -= 1

    # --- 4.2. Apply Gravity and Friction ---

    # Apply gravity
    rocket_vy += GRAVITY
    
    # Simple air resistance/damping for horizontal movement
    rocket_vx *= 0.99 

    # --- 4.3. Update Position ---
    
    rocket_x += rocket_vx
    rocket_y += rocket_vy

    # --- 4.4. Check Boundary Conditions ---

    # Clamp rocket to screen boundaries horizontally
    if rocket_x < 0:
        rocket_x = 0
        rocket_vx = 0 # Stop horizontal movement
    if rocket_x > WIDTH:
        rocket_x = WIDTH
        rocket_vx = 0 # Stop horizontal movement

    # Check for landing on the ground (anywhere, crash)
    rocket_bottom_y = rocket_y + ROCKET_SIZE * 2
    if rocket_bottom_y >= HEIGHT - 5: # 5px margin above the absolute bottom
        game_state = "CRASHED"
        game_message = "CRASH! You hit the ground too hard!"
        # Lock position to ground level
        rocket_y = HEIGHT - 5 - ROCKET_SIZE * 2
        rocket_vx = 0
        rocket_vy = 0
    
    # Return thrust state for drawing fire plumes
    return is_thrusting

def check_landing_collision():
    """Checks for successful or failed landing on the pad."""
    global rocket_x, rocket_y, rocket_vx, rocket_vy, game_state, game_message
    
    if game_state != "PLAYING":
        return

    # Rocket collision rectangle (bottom center)
    rocket_rect = pygame.Rect(rocket_x - ROCKET_SIZE // 2, rocket_y + ROCKET_SIZE * 2 - 5, ROCKET_SIZE, 10)
    
    # Landing Pad surface rectangle (where the landing is safe)
    pad_rect = pygame.Rect(PAD_X_START, PAD_Y - 5, PAD_WIDTH, 10)

    # Check for collision with pad's surface Y level
    if rocket_rect.colliderect(pad_rect):
        
        # Check safe landing conditions
        if abs(rocket_vy) <= MAX_SAFE_VELOCITY:
            game_state = "LANDED"
            game_message = "SUCCESS! Safe landing achieved."
            color = LIGHT_BLUE
        else:
            game_state = "CRASHED"
            game_message = f"CRASH! Velocity was too high ({abs(rocket_vy):.2f})."
            color = WHITE
            
        # Stop all movement and lock position
        rocket_vx = 0
        rocket_vy = 0
        rocket_y = PAD_Y - ROCKET_SIZE * 2 # Lock position to the pad surface
        
    # Check for running out of fuel while playing
    if fuel <= 0 and game_state == "PLAYING":
        draw_text(DISPLAYSURF, "FUEL EMPTY!", WIDTH - 120, 10, FONT, RED)


# --- 5. MAIN GAME LOOP ---

def game_loop():
    global game_state, game_message
    
    # Start the game
    reset_game()

    while True:
        # --- 5.1. Event Handling ---
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # Restart game on spacebar press after win/loss
            if game_state in ["LANDED", "CRASHED", "READY"] and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                reset_game()

        # Get all keys currently pressed (for continuous movement)
        keys_pressed = pygame.key.get_pressed()
        
        # --- 5.2. Update Logic ---
        
        is_thrusting = update_physics(keys_pressed)
        check_landing_collision()

        # --- 5.3. Drawing ---

        # Draw background (Space)
        DISPLAYSURF.fill(DARK_GRAY) 
        
        # Draw ground
        pygame.draw.rect(DISPLAYSURF, GRAY, (0, PAD_Y + 5, WIDTH, HEIGHT - PAD_Y - 5))
        
        # Draw pad
        draw_landing_pad(DISPLAYSURF, PAD_X_START, PAD_Y, PAD_WIDTH)
        
        # Draw fuel and velocity stats
        fuel_display = max(0, fuel) # Ensure fuel doesn't show negative
        draw_text(DISPLAYSURF, f"Fuel: {fuel_display}", 10, 10, FONT, WHITE)
        draw_text(DISPLAYSURF, f"V-Speed: {rocket_vy:.2f}", 10, 35, FONT, WHITE)
        draw_text(DISPLAYSURF, f"H-Speed: {rocket_vx:.2f}", 10, 60, FONT, WHITE)
        draw_text(DISPLAYSURF, f"Max Safe V: {MAX_SAFE_VELOCITY:.1f}", 10, 85, FONT, YELLOW)


        # Draw rocket and plumes
        draw_fire_plumes(DISPLAYSURF, int(rocket_x), int(rocket_y), is_thrusting)
        draw_rocket(DISPLAYSURF, int(rocket_x), int(rocket_y), ROCKET_SIZE)
        
        # Draw instruction/status messages
        if game_state != "PLAYING":
            # Dark overlay for better readability
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            DISPLAYSURF.blit(overlay, (0, 0))
            
            # Main Message
            if game_state == "READY":
                 message = "PRESS SPACE TO START"
            elif game_state == "LANDED":
                 message = "LANDING SUCCESSFUL!"
            elif game_state == "CRASHED":
                 message = "MISSION FAILED (CRASHED)"

            draw_text(DISPLAYSURF, message, WIDTH // 2 - LARGE_FONT.size(message)[0] // 2, HEIGHT // 3, LARGE_FONT, YELLOW if game_state == "LANDED" else RED)
            
            # Sub-message (status/instructions)
            draw_text(DISPLAYSURF, game_message, WIDTH // 2 - FONT.size(game_message)[0] // 2, HEIGHT // 3 + 60, FONT, WHITE)
            draw_text(DISPLAYSURF, "Press SPACE to try again.", WIDTH // 2 - FONT.size("Press SPACE to try again.")[0] // 2, HEIGHT // 3 + 100, FONT, WHITE)


        # Final display update
        pygame.display.flip()

        # Cap the frame rate
        CLOCK.tick(FPS)

# Ensure the game loop starts only when the script is run directly
if __name__ == '__main__':
    game_loop()
