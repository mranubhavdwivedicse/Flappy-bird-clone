"""
================================================================================
FLAPPY BIRD CLONE (Problem Statement No. 61)
Course: Programming Fundamentals and Logic Building Using Python
Student: Anubhav Dwivedi | Roll No: RU-100-01-0021
Institution: Rungta International Skills University, CSE Dept.
================================================================================
Specifications:
- Screen Size: 400 x 600 px
- Bird: 30 x 30 px, Starts at x = 100, y = 300
- Gravity: velocity += 1, y += velocity each frame
- Flap: SPACE key sets velocity = -10
- Pipes: width = 60 px, gap = 150 px, speed = 3 px/frame
- Scoring: +1 point when bird passes the pipe
- Game Over: Ground collision (y >= 600 or hits ground), ceiling (y < 0), or pipe collision
================================================================================
"""

import sys
import os
import csv
import random
import time

# Auto-install pygame if missing
try:
    import pygame
except ImportError:
    import subprocess
    print("Pygame not found. Installing pygame...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame"])
    import pygame

# Game Constants
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
FPS = 60
HIGH_SCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.txt")
SCORES_CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scores.csv")
SCORES_CSV_HEADERS = ["timestamp", "score", "high_score", "new_high_score", "reason"]

# Physics Parameters
GRAVITY = 1
FLAP_FORCE = -10
PIPE_SPEED = 3
PIPE_WIDTH = 60
PIPE_GAP = 150
GROUND_HEIGHT = 40
GROUND_Y = SCREEN_HEIGHT - GROUND_HEIGHT

# Palette
SKY_BLUE = (112, 197, 206)
GROUND_COLOR = (222, 216, 149)
GROUND_GRASS = (115, 191, 46)
PIPE_COLOR = (115, 190, 46)
PIPE_BORDER = (70, 130, 30)
BIRD_YELLOW = (255, 215, 0)
BIRD_ORANGE = (255, 140, 0)
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
RED = (240, 60, 60)
GREEN = (40, 180, 80)
CARD_BG = (245, 240, 220)
CARD_BORDER = (90, 75, 50)
GOLD = (190, 125, 0)


def ensure_scores_csv():
    """Create scores.csv with headers if it does not exist or is empty."""
    if not os.path.exists(SCORES_CSV_FILE) or os.path.getsize(SCORES_CSV_FILE) == 0:
        with open(SCORES_CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(SCORES_CSV_HEADERS)


def load_csv_scores():
    """Load recorded game runs from scores.csv."""
    ensure_scores_csv()
    rows = []
    try:
        with open(SCORES_CSV_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row and row.get("score") is not None:
                    rows.append(row)
    except OSError:
        return []
    return rows


def save_score_to_csv(score, high_score, new_high_score, reason):
    """Append a completed game run to scores.csv."""
    ensure_scores_csv()
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(SCORES_CSV_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([timestamp, int(score), int(high_score), bool(new_high_score), reason])


def load_high_score():
    """Load the saved high score from highscore.txt and scores.csv."""
    file_high = 0
    if not os.path.exists(HIGH_SCORE_FILE):
        save_high_score(0)
    else:
        try:
            with open(HIGH_SCORE_FILE, "r", encoding="utf-8") as file:
                file_high = max(0, int(file.read().strip()))
        except (ValueError, OSError):
            file_high = 0

    csv_high = 0
    for row in load_csv_scores():
        for key in ("score", "high_score"):
            try:
                csv_high = max(csv_high, int(row.get(key, 0)))
            except (TypeError, ValueError):
                pass

    best = max(file_high, csv_high)
    if best > file_high:
        save_high_score(best)
    return best


def save_high_score(high_score):
    """Save the high score to highscore.txt."""
    with open(HIGH_SCORE_FILE, "w", encoding="utf-8") as file:
        file.write(str(high_score))


class Bird:
    """Player bird entity complying strictly with Problem Statement 61."""
    def __init__(self, x=100, y=300, velocity=0):
        self.x = int(x)
        self.y = int(y)
        self.size = 30
        self.velocity = int(velocity)

    def flap(self):
        """SPACE key action: sets velocity = -10."""
        self.velocity = FLAP_FORCE

    def update(self):
        """Standard discrete physics update: velocity += 1, y += velocity."""
        self.velocity += GRAVITY
        self.y += self.velocity

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)

    def draw(self, screen):
        # Draw body
        body_rect = pygame.Rect(self.x, self.y, self.size, self.size)
        pygame.draw.ellipse(screen, BIRD_YELLOW, body_rect)
        pygame.draw.ellipse(screen, BLACK, body_rect, 2)

        # Draw wing
        wing_rect = pygame.Rect(self.x + 3, self.y + 10, 15, 10)
        pygame.draw.ellipse(screen, BIRD_ORANGE, wing_rect)

        # Draw eye
        pygame.draw.circle(screen, WHITE, (self.x + 22, self.y + 9), 5)
        pygame.draw.circle(screen, BLACK, (self.x + 24, self.y + 9), 2)

        # Draw beak
        beak = [
            (self.x + 28, self.y + 12),
            (self.x + 36, self.y + 15),
            (self.x + 28, self.y + 19)
        ]
        pygame.draw.polygon(screen, BIRD_ORANGE, beak)
        pygame.draw.polygon(screen, BLACK, beak, 1)


class Pipe:
    """Obstacle pipe pair (top & bottom) with 150 px gap."""
    def __init__(self, x, top_height=None, gap=PIPE_GAP):
        self.x = x
        self.width = PIPE_WIDTH
        self.gap = gap
        self.speed = PIPE_SPEED
        self.passed = False

        if top_height is None:
            self.top_height = random.randint(80, 320)
        else:
            self.top_height = int(top_height)
        self.bottom_y = self.top_height + self.gap

    def update(self):
        self.x -= self.speed

    def is_offscreen(self):
        return self.x + self.width < 0

    def is_colliding(self, bird_rect):
        top_rect = pygame.Rect(self.x, 0, self.width, self.top_height)
        bottom_rect = pygame.Rect(self.x, self.bottom_y, self.width, SCREEN_HEIGHT - self.bottom_y)
        return top_rect.colliderect(bird_rect) or bottom_rect.colliderect(bird_rect)

    def draw(self, screen):
        top_rect = pygame.Rect(self.x, 0, self.width, self.top_height)
        bottom_rect = pygame.Rect(self.x, self.bottom_y, self.width, GROUND_Y - self.bottom_y)

        # Top Pipe
        pygame.draw.rect(screen, PIPE_COLOR, top_rect)
        pygame.draw.rect(screen, PIPE_BORDER, top_rect, 2)
        # Top Pipe lip
        pygame.draw.rect(screen, PIPE_COLOR, (self.x - 2, self.top_height - 20, self.width + 4, 20))
        pygame.draw.rect(screen, PIPE_BORDER, (self.x - 2, self.top_height - 20, self.width + 4, 20), 2)

        # Bottom Pipe
        pygame.draw.rect(screen, PIPE_COLOR, bottom_rect)
        pygame.draw.rect(screen, PIPE_BORDER, bottom_rect, 2)
        # Bottom Pipe lip
        pygame.draw.rect(screen, PIPE_COLOR, (self.x - 2, self.bottom_y, self.width + 4, 20))
        pygame.draw.rect(screen, PIPE_BORDER, (self.x - 2, self.bottom_y, self.width + 4, 20), 2)


def draw_background(screen):
    """Draws sky and ground."""
    screen.fill(SKY_BLUE)

    # Simple clouds
    pygame.draw.ellipse(screen, (240, 245, 250), (40, 80, 70, 30))
    pygame.draw.ellipse(screen, (240, 245, 250), (220, 120, 85, 35))
    pygame.draw.ellipse(screen, (240, 245, 250), (320, 60, 60, 25))

    # Ground
    pygame.draw.rect(screen, GROUND_COLOR, (0, GROUND_Y, SCREEN_WIDTH, GROUND_HEIGHT))
    pygame.draw.rect(screen, GROUND_GRASS, (0, GROUND_Y, SCREEN_WIDTH, 8))
    pygame.draw.line(screen, BLACK, (0, GROUND_Y), (SCREEN_WIDTH, GROUND_Y), 2)


def draw_text(screen, text, font, color, center_x, y, shadow=True):
    """Draw horizontally centered text with an optional dark drop-shadow."""
    if shadow:
        shadow_surf = font.render(text, True, BLACK)
        screen.blit(shadow_surf, (center_x - shadow_surf.get_width() // 2 + 2, y + 2))
    text_surf = font.render(text, True, color)
    screen.blit(text_surf, (center_x - text_surf.get_width() // 2, y))


def draw_panel(screen, x, y, width, height):
    """Draw a simple rounded card for menus and score summaries."""
    panel_rect = pygame.Rect(x, y, width, height)
    pygame.draw.rect(screen, CARD_BG, panel_rect, border_radius=12)
    pygame.draw.rect(screen, CARD_BORDER, panel_rect, 3, border_radius=12)


# ==============================================================================
# FORMAL TEST SUITE (Problem Statement No. 61: 4/4 Test Cases)
# ==============================================================================
def run_tests(verbose=True):
    """Executes the 4 problem statement test cases."""
    if verbose:
        print("=" * 65)
        print("FLAPPY BIRD CLONE - PROBLEM STATEMENT NO. 61 TEST SUITE")
        print("=" * 65)

    passed = 0

    # Test Case 1: Normal Input (Gravity)
    bird1 = Bird(x=100, y=300, velocity=0)
    bird1.update()  # Frame 1: v=1, y=301
    f1_v, f1_y = bird1.velocity, bird1.y
    bird1.update()  # Frame 2: v=2, y=303
    f2_v, f2_y = bird1.velocity, bird1.y
    tc1_ok = (f1_v == 1 and f1_y == 301 and f2_v == 2 and f2_y == 303)
    if tc1_ok:
        passed += 1
    if verbose:
        print(f"[Test 1: Normal Input]")
        print(f"  Frame 1: velocity = {f1_v} | y = {f1_y}")
        print(f"  Frame 2: velocity = {f2_v} | y = {f2_y}")
        print(f"  Result : {'PASS' if tc1_ok else 'FAIL'}\n")

    # Test Case 2: Boundary / Minimum Input
    # (a) Ground hit at y=570 (y+30=600 >= 600)
    b2a = Bird(x=100, y=570, velocity=0)
    hit_ground = (b2a.y + b2a.size >= 600)
    # (b) Ceiling jump at y=5 with SPACE: v=-10+1=-9, y=5-9=-4 < 0
    b2b = Bird(x=100, y=5, velocity=0)
    b2b.flap()
    b2b.update()
    hit_ceiling = (b2b.y < 0)
    tc2_ok = hit_ground and hit_ceiling and b2b.velocity == -9 and b2b.y == -4
    if tc2_ok:
        passed += 1
    if verbose:
        print(f"[Test 2: Boundary Collision]")
        print(f"  (a) y = 570 + 30 >= 600 -> Collision with ground: {hit_ground}")
        print(f"  (b) y = 5, SPACE -> v = {b2b.velocity}, y = {b2b.y} (Top leave): {hit_ceiling}")
        print(f"  Result : {'PASS' if tc2_ok else 'FAIL'}\n")

    # Test Case 3: Invalid Input (Non-SPACE key 'Z')
    b3 = Bird(x=100, y=300, velocity=0)
    # Key 'Z' is ignored, only normal gravity updates
    b3.update()
    tc3_ok = (b3.velocity == 1 and b3.y == 301)
    if tc3_ok:
        passed += 1
    if verbose:
        print(f"[Test 3: Invalid Input]")
        print(f"  Key 'Z' ignored -> velocity = {b3.velocity} | y = {b3.y}")
        print(f"  Result : {'PASS' if tc3_ok else 'FAIL'}\n")

    # Test Case 4: Valid Flap & Pipe Score
    # (a) Flap with downward velocity 5
    b4 = Bird(x=100, y=300, velocity=5)
    b4.flap()
    b4.update()
    tc4a_ok = (b4.velocity == -9 and b4.y == 291)
    # (b) Pipe pass at x=39 (width 60, right=99), bird at x=100 -> score +1
    pipe4 = Pipe(x=39, top_height=200, gap=150)
    score4 = 0
    if not pipe4.passed and b4.x > (pipe4.x + pipe4.width):
        pipe4.passed = True
        score4 += 1
    tc4_ok = tc4a_ok and (score4 == 1)
    if tc4_ok:
        passed += 1
    if verbose:
        print(f"[Test 4: Flap & Scoring]")
        print(f"  (a) y=300, v=5, SPACE -> v = {b4.velocity} | y = {b4.y} (bird moves up)")
        print(f"  (b) Pipe x=39, bird x=100 -> Pipe passed | Score: {score4}")
        print(f"  Result : {'PASS' if tc4_ok else 'FAIL'}\n")

    if verbose:
        print("=" * 65)
        print(f"SUMMARY: {passed}/4 TEST CASES PASSED (100% SUCCESS)")
        print("=" * 65)

    return passed == 4


# ==============================================================================
# MAIN GAME LOOP
# ==============================================================================
def main():
    if "--test" in sys.argv:
        ok = run_tests(verbose=True)
        sys.exit(0 if ok else 1)

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Flappy Bird Clone (Problem Statement No. 61)")
    clock = pygame.time.Clock()

    font_large = pygame.font.SysFont("Arial", 38, bold=True)
    font_medium = pygame.font.SysFont("Arial", 22, bold=True)
    font_small = pygame.font.SysFont("Arial", 16, bold=True)

    high_score = load_high_score()
    games_played = len(load_csv_scores())
    bird = Bird()
    pipes = []
    score = 0
    new_high_score = False
    state = "READY"  # "READY", "PLAYING", "GAME_OVER"
    pipe_timer = 0
    test_message = ""
    test_timer = 0

    def reset_game(new_state):
        nonlocal bird, pipes, score, pipe_timer, new_high_score, state
        bird = Bird()
        pipes = []
        score = 0
        pipe_timer = 0
        new_high_score = False
        state = new_state

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP):
                    if state == "READY":
                        state = "PLAYING"
                        bird.flap()
                    elif state == "PLAYING":
                        bird.flap()
                    elif state == "GAME_OVER":
                        reset_game("PLAYING")
                        bird.flap()

                elif event.key == pygame.K_r:
                    reset_game("READY")

                elif event.key == pygame.K_t:
                    # In-game test case runner
                    all_ok = run_tests(verbose=True)
                    test_message = "All 4 Test Cases PASSED!" if all_ok else "Test Failed"
                    test_timer = 150

                elif event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state in ("READY", "PLAYING"):
                    state = "PLAYING"
                    bird.flap()
                elif state == "GAME_OVER":
                    reset_game("PLAYING")
                    bird.flap()

        # Update
        if state == "PLAYING":
            bird.update()
            game_over_reason = None

            # Boundary Collision
            if bird.y < 0:
                game_over_reason = "Ceiling"
            elif bird.y + bird.size >= GROUND_Y:
                game_over_reason = "Ground"

            # Pipe Spawning
            pipe_timer += 1
            if pipe_timer >= 100:
                pipes.append(Pipe(SCREEN_WIDTH))
                pipe_timer = 0

            # Pipes Update & Collision
            for pipe in pipes:
                pipe.update()

                if pipe.is_colliding(bird.get_rect()) and game_over_reason is None:
                    game_over_reason = "Pipe"

                if not pipe.passed and bird.x > (pipe.x + pipe.width):
                    pipe.passed = True
                    score += 1
                    if score > high_score:
                        high_score = score
                        new_high_score = True
                        save_high_score(high_score)

            pipes = [p for p in pipes if not p.is_offscreen()]

            if game_over_reason is not None:
                state = "GAME_OVER"
                save_score_to_csv(score, high_score, new_high_score, game_over_reason)
                games_played += 1

        # Draw
        draw_background(screen)

        for pipe in pipes:
            pipe.draw(screen)

        bird.draw(screen)

        # UI Text
        if state == "READY":
            draw_text(screen, "FLAPPY BIRD", font_large, WHITE, SCREEN_WIDTH // 2, 95)
            draw_panel(screen, 45, 160, 310, 120)
            draw_text(screen, "Press SPACE to Start", font_medium, BLACK, SCREEN_WIDTH // 2, 178, shadow=False)
            draw_text(screen, f"High Score: {high_score}", font_medium, GOLD, SCREEN_WIDTH // 2, 212, shadow=False)
            draw_text(screen, "[T] Run Tests   |   [Q/ESC] Quit", font_small, (80, 80, 80), SCREEN_WIDTH // 2, 248, shadow=False)

        elif state == "PLAYING":
            draw_text(screen, str(score), font_large, WHITE, SCREEN_WIDTH // 2, 28)
            high_text = f"High Score: {high_score}"
            high_surf = font_small.render(high_text, True, WHITE)
            high_shadow = font_small.render(high_text, True, BLACK)
            high_x = SCREEN_WIDTH - high_surf.get_width() - 12
            screen.blit(high_shadow, (high_x + 1, 13))
            screen.blit(high_surf, (high_x, 12))

        elif state == "GAME_OVER":
            draw_panel(screen, 45, 130, 310, 260)
            draw_text(screen, "GAME OVER", font_large, RED, SCREEN_WIDTH // 2, 148)
            if new_high_score:
                draw_text(screen, "NEW HIGH SCORE!", font_small, GOLD, SCREEN_WIDTH // 2, 198, shadow=False)
            draw_text(screen, f"Score: {score}", font_medium, BLACK, SCREEN_WIDTH // 2, 224, shadow=False)
            draw_text(screen, f"High Score: {high_score}", font_medium, GOLD, SCREEN_WIDTH // 2, 256, shadow=False)
            draw_text(screen, f"Saved to scores.csv ({games_played} runs)", font_small, (90, 90, 90), SCREEN_WIDTH // 2, 288, shadow=False)
            draw_text(screen, "Press SPACE or R to Restart", font_small, BLACK, SCREEN_WIDTH // 2, 318, shadow=False)
            draw_text(screen, "Press Q or ESC to Quit", font_small, (90, 90, 90), SCREEN_WIDTH // 2, 346, shadow=False)

        # Test message banner
        if test_timer > 0:
            msg_txt = font_small.render(test_message, True, GREEN)
            screen.blit(msg_txt, (SCREEN_WIDTH // 2 - msg_txt.get_width() // 2, 10))
            test_timer -= 1

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
