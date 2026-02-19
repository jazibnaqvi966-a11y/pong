import pygame
import sys
import random
import math

pygame.init()

# ---------------------------
# WINDOW SETTINGS
# ---------------------------
WIDTH, HEIGHT = 1100, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RETRO PONG 32‑BIT HUMAN AI")

clock = pygame.time.Clock()
FPS = 60

# ---------------------------
# COLORS
# ---------------------------
BG_COLOR = (8, 8, 24)
WHITE = (240, 240, 240)
NEON_BLUE = (0, 220, 255)
NEON_PINK = (255, 0, 200)
NEON_GREEN = (57, 255, 20)
GRID_COLOR = (25, 25, 70)

# ---------------------------
# FONT
# ---------------------------
pixel_font = pygame.font.SysFont("consolas", 32, bold=True)
title_font = pygame.font.SysFont("consolas", 70, bold=True)
score_font = pygame.font.SysFont("consolas", 60, bold=True)

# ---------------------------
# GAME SETTINGS
# ---------------------------
player_sensitivity = 7
ball_base_speed = 6
ai_difficulty = 6

menu_index = 0
menu_items = ["Start Game", "Sensitivity", "Ball Speed", "AI Difficulty", "Quit"]

# ---------------------------
# GAME OBJECTS
# ---------------------------
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 110

player = pygame.Rect(50, HEIGHT // 2 - 55, PADDLE_WIDTH, PADDLE_HEIGHT)
ai = pygame.Rect(WIDTH - 65, HEIGHT // 2 - 55, PADDLE_WIDTH, PADDLE_HEIGHT)
ball = pygame.Rect(WIDTH // 2 - 10, HEIGHT // 2 - 10, 20, 20)

ball_speed_x = ball_base_speed
ball_speed_y = ball_base_speed
ball_trail = []

player_score = 0
ai_score = 0

game_state = "tutorial"

# ---------------------------
# STAR BACKGROUND
# ---------------------------
star_count = 120
stars = []
for _ in range(star_count):
    x = random.randrange(0, WIDTH)
    y = random.randrange(0, HEIGHT)
    speed = random.uniform(0.3, 1.2)
    stars.append([x, y, speed])

background_mode = 0
mode_timer = 0

# ---------------------------
# MASCOT (TUTORIAL)
# ---------------------------
mascot_surf = pygame.Surface((60, 60), pygame.SRCALPHA)
pygame.draw.circle(mascot_surf, NEON_PINK, (30, 30), 30)

# ---------------------------
# AI HUMAN VARIABLES
# ---------------------------
ai_target_y = ai.centery
ai_react_timer = 0

# ---------------------------
# HELPERS
# ---------------------------
def draw_pixel_text(text, font, color, x, y):
    surf = font.render(text, True, color)
    screen.blit(surf, (x, y))

def draw_stars():
    global stars
    for star in stars:
        if background_mode == 0:
            star[0] += star[2] * 0.4
            star[1] += star[2] * 0.3
        elif background_mode == 1:
            star[1] += star[2] * 1.2
        else:
            star[2] += math.sin(pygame.time.get_ticks() * 0.002)

        if star[0] > WIDTH:
            star[0] = 0
        if star[1] > HEIGHT:
            star[1] = 0

        alpha = max(0, min(255, int(100 + 155 * math.sin(star[2]*7))))
        pygame.draw.circle(screen, (alpha, alpha, alpha), (int(star[0]), int(star[1])), 2)

def draw_ball_trail():
    length = len(ball_trail)
    for i, pos in enumerate(reversed(ball_trail)):
        size = 16 - i // 2
        if size < 2: size = 2
        alpha = max(10, 180 - i * 6)
        trail_surf = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(trail_surf, (*NEON_GREEN, alpha), (size//2, size//2), size//2)
        screen.blit(trail_surf, (pos[0] - size//2 + 10, pos[1] - size//2 + 10))

def reset_ball():
    global ball_speed_x, ball_speed_y, ball_trail
    ball.center = (WIDTH//2, HEIGHT//2)
    ball_speed_x = ball_base_speed * random.choice((1, -1))
    ball_speed_y = ball_base_speed * random.choice((1, -1))
    ball_trail.clear()

def draw_glow_rect(rect, color):
    glow = pygame.Surface((rect.width+20, rect.height+20), pygame.SRCALPHA)
    pygame.draw.rect(glow, (*color, 80), glow.get_rect(), border_radius=6)
    screen.blit(glow, (rect.x - 10, rect.y - 10))
    pygame.draw.rect(screen, color, rect, border_radius=6)

def predict_ai(ball_rect, ai_rect):
    if ball_speed_x > 0:
        t = (ai_rect.left - ball_rect.right) / ball_speed_x
        predicted_y = ball_rect.top + ball_speed_y * t
        while predicted_y < 0 or predicted_y > HEIGHT - ball.height:
            if predicted_y < 0:
                predicted_y = -predicted_y
            if predicted_y > HEIGHT - ball.height:
                predicted_y = 2*(HEIGHT - ball.height) - predicted_y
        return predicted_y
    else:
        return ai_rect.top

# ---------------------------
# MAIN LOOP
# ---------------------------
running = True
while running:
    dt = clock.tick(FPS)
    mode_timer += 1
    if mode_timer > FPS * 8:
        background_mode = (background_mode + 1) % 3
        mode_timer = 0

    screen.fill(BG_COLOR)
    draw_stars()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if game_state == "tutorial":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                game_state = "menu"

        elif game_state == "menu":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    menu_index = (menu_index - 1) % len(menu_items)
                if event.key == pygame.K_DOWN:
                    menu_index = (menu_index + 1) % len(menu_items)
                if event.key == pygame.K_LEFT:
                    if menu_items[menu_index] == "Sensitivity":
                        player_sensitivity = max(3, player_sensitivity - 1)
                    if menu_items[menu_index] == "Ball Speed":
                        ball_base_speed = max(3, ball_base_speed - 1)
                    if menu_items[menu_index] == "AI Difficulty":
                        ai_difficulty = max(1, ai_difficulty - 1)
                if event.key == pygame.K_RIGHT:
                    if menu_items[menu_index] == "Sensitivity":
                        player_sensitivity += 1
                    if menu_items[menu_index] == "Ball Speed":
                        ball_base_speed += 1
                    if menu_items[menu_index] == "AI Difficulty":
                        ai_difficulty += 1
                if event.key == pygame.K_RETURN:
                    if menu_items[menu_index] == "Start Game":
                        player_score = ai_score = 0
                        reset_ball()
                        game_state = "game"
                    if menu_items[menu_index] == "Quit":
                        running = False

        elif game_state == "game":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                game_state = "menu"

    # ---------------------------
    # TUTORIAL SCREEN
    # ---------------------------
    if game_state == "tutorial":
        draw_pixel_text("HOW TO PLAY", title_font, NEON_PINK, WIDTH//2 - 220, 60)
        lines = [
            "W/S : Move Paddle",
            "ESC : Pause Menu",
            "",
            "Use LEFT/RIGHT to adjust settings in menu.",
            "",
            "Press SPACE to continue..."
        ]
        for i, text in enumerate(lines):
            draw_pixel_text(text, pixel_font, WHITE, WIDTH//2 - 230, 220 + i*40)
        screen.blit(mascot_surf, (WIDTH//2 - 350, 220))

    # ---------------------------
    # MENU SCREEN
    # ---------------------------
    elif game_state == "menu":
        draw_pixel_text("RETRO PONG", title_font, NEON_PINK, WIDTH//2 - 240, 60)
        for i, item in enumerate(menu_items):
            col = NEON_GREEN if i == menu_index else WHITE
            text = item
            if item == "Sensitivity":
                text += f": {player_sensitivity}"
            if item == "Ball Speed":
                text += f": {ball_base_speed}"
            if item == "AI Difficulty":
                text += f": {ai_difficulty}"
            draw_pixel_text(text, pixel_font, col, WIDTH//2 - 230, 240 + i*50)

    # ---------------------------
    # GAME SCREEN
    # ---------------------------
    elif game_state == "game":
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w] and player.top > 0:
            player.y -= player_sensitivity
        if keys[pygame.K_s] and player.bottom < HEIGHT:
            player.y += player_sensitivity

        # HUMANIZED AI
        ai_react_timer += 1
        reaction_delay = max(5, 20 - ai_difficulty*2)
        if ai_react_timer >= reaction_delay:
            predicted_y = predict_ai(ball, ai)
            error = random.randint(-25, 25) * (10 - ai_difficulty)/10
            ai_target_y = predicted_y + error
            ai_react_timer = 0

        if ai.centery < ai_target_y:
            ai.y += min(ai_difficulty + random.randrange(0,2), ai_target_y - ai.centery)
        elif ai.centery > ai_target_y:
            ai.y -= min(ai_difficulty + random.randrange(0,2), ai.centery - ai_target_y)
        ai.y = max(0, min(HEIGHT - PADDLE_HEIGHT, ai.y))

        # Move Ball
        ball.x += ball_speed_x
        ball.y += ball_speed_y

        if ball.top <= 0 or ball.bottom >= HEIGHT:
            ball_speed_y *= -1

        if ball.colliderect(player) or ball.colliderect(ai):
            ball_speed_x *= -1.05

        if ball.left <= 0:
            ai_score += 1
            reset_ball()
        if ball.right >= WIDTH:
            player_score += 1
            reset_ball()

        # Ball Trail
        ball_trail.append(ball.center)
        if len(ball_trail) > 25:
            ball_trail.pop(0)
        draw_ball_trail()

        # Draw paddles
        draw_glow_rect(player, NEON_BLUE)
        draw_glow_rect(ai, NEON_PINK)

        # Center line
        pygame.draw.aaline(screen, WHITE, (WIDTH//2, 0), (WIDTH//2, HEIGHT))

        # Score
        draw_pixel_text(f"{player_score}   {ai_score}", score_font, WHITE, WIDTH//2 - 90, 20)

    pygame.display.flip()

pygame.quit()
sys.exit()
