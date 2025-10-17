import pygame
import random
import os
import time
import numpy as np
from PIL import Image

IMAGE_DIR = "reference_images"
DISPLAY_TIME = 5
CANVAS_SIZE = (400, 400)
WINDOW_SIZE = (950, 600)
PLAYERS = ["Player 1", "Player 2"]

def load_reference_images(directory):
    valid_ext = ('.png', '.jpg', '.jpeg', '.bmp')
    paths = []
    for f in os.listdir(directory):
        if f.lower().endswith(valid_ext):
            full_path = os.path.join(directory, f)
            try:
                pygame.image.load(full_path)
                paths.append(full_path)
            except pygame.error:
                print(f"Skipping unsupported image: {f}")
    return paths

def image_similarity(img1_path, img2_path):
    """Scaled MSE similarity (0–100, higher = better)"""
    img1 = Image.open(img1_path).resize(CANVAS_SIZE).convert("RGB")
    img2 = Image.open(img2_path).resize(CANVAS_SIZE).convert("RGB")
    arr1 = np.array(img1, dtype=np.float32)
    arr2 = np.array(img2, dtype=np.float32)
    mse = np.mean((arr1 - arr2) ** 2)
    score = max(0, 100 - (mse / 1000))
    return round(score, 2)

def show_message(screen, text, subtext=None, color=(0, 0, 0), wait=2):
    font = pygame.font.Font(None, 60)
    screen.fill((255, 255, 255))
    text_surf = font.render(text, True, color)
    rect = text_surf.get_rect(center=(WINDOW_SIZE[0]//2, WINDOW_SIZE[1]//2 - 50))
    screen.blit(text_surf, rect)
    if subtext:
        small = pygame.font.Font(None, 40)
        s = small.render(subtext, True, (60, 60, 60))
        screen.blit(s, s.get_rect(center=(WINDOW_SIZE[0]//2, WINDOW_SIZE[1]//2 + 40)))
    pygame.display.flip()
    time.sleep(wait)

def show_reference(screen, image_path, duration):
    img = pygame.image.load(image_path)
    img = pygame.transform.scale(img, CANVAS_SIZE)
    rect = img.get_rect(center=(WINDOW_SIZE[0] // 2, WINDOW_SIZE[1] // 2))
    start = time.time()
    while time.time() - start < duration:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); exit()
        screen.fill((255, 255, 255))
        screen.blit(img, rect)
        pygame.display.flip()

def flood_fill(surface, start_pos, target_color, replacement_color):
    """Simple non-recursive fill."""
    if target_color == replacement_color:
        return
    w, h = surface.get_size()
    stack = [start_pos]
    while stack:
        x, y = stack.pop()
        if x < 0 or x >= w or y < 0 or y >= h:
            continue
        if surface.get_at((x, y)) != target_color:
            continue
        surface.set_at((x, y), replacement_color)
        stack.extend([(x+1, y), (x-1, y), (x, y+1), (x, y-1)])

def drawing_phase(screen, player_name):
    canvas = pygame.Surface(CANVAS_SIZE)
    canvas.fill((255, 255, 255))
    colors = [(0,0,0),(255,0,0),(0,128,0),(0,0,255),
              (255,255,0),(255,165,0),(255,192,203)]
    current_color = (0,0,0)
    brush_radius = 5
    tool = "brush"
    clock = pygame.time.Clock()
    drawing = True

    show_message(screen, f"{player_name}'s Turn!", "Click buttons to draw, ENTER when done", wait=2)

    # Button rectangles
    buttons = {
        "brush": pygame.Rect(550, 100, 100, 40),
        "eraser": pygame.Rect(550, 150, 100, 40),
        "fill": pygame.Rect(550, 200, 100, 40),
        "clear": pygame.Rect(550, 250, 100, 40),
        "smaller": pygame.Rect(550, 310, 45, 40),
        "larger": pygame.Rect(605, 310, 45, 40),
    }

    def draw_buttons():
        font = pygame.font.Font(None, 30)
        for name, rect in buttons.items():
            label = name.capitalize()
            color = (180, 220, 180) if tool == name else (230, 230, 230)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, (0, 0, 0), rect, 2)
            txt = font.render(label if name not in ["smaller", "larger"] else ("−" if name=="smaller" else "+"), True, (0,0,0))
            screen.blit(txt, txt.get_rect(center=rect.center))

    def draw_palette():
        x, y = 700, 100
        for c in colors:
            rect = pygame.Rect(x, y, 40, 40)
            pygame.draw.rect(screen, c, rect)
            if c == current_color:
                pygame.draw.rect(screen, (0, 0, 0), rect, 3)
            y += 50
        return x, y

    while drawing:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                drawing = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()

                # Palette
                px, py = 700, 100
                if px <= mx <= px+40 and py <= my <= py + len(colors)*50:
                    idx = (my - py) // 50
                    if 0 <= idx < len(colors):
                        current_color = colors[idx]
                
                # Buttons
                for name, rect in buttons.items():
                    if rect.collidepoint(mx, my):
                        if name == "clear": canvas.fill((255,255,255))
                        elif name == "smaller": brush_radius = max(1, brush_radius - 1)
                        elif name == "larger": brush_radius = min(50, brush_radius + 1)
                        else: tool = name

                # Canvas actions
                if 100 <= mx < 100+CANVAS_SIZE[0] and 100 <= my < 100+CANVAS_SIZE[1]:
                    if tool == "fill":
                        lx, ly = mx - 100, my - 100
                        target_color = canvas.get_at((lx, ly))
                        flood_fill(canvas, (lx, ly), target_color, current_color)

        if pygame.mouse.get_pressed()[0]:
            mx, my = pygame.mouse.get_pos()
            if 100 <= mx < 100+CANVAS_SIZE[0] and 100 <= my < 100+CANVAS_SIZE[1]:
                if tool in ("brush", "eraser"):
                    color = (255,255,255) if tool == "eraser" else current_color
                    pygame.draw.circle(canvas, color, (mx-100, my-100), brush_radius)

        # Draw UI
        screen.fill((240,240,240))
        pygame.draw.rect(screen, (0,0,0), (100,100,*CANVAS_SIZE), 2)
        screen.blit(canvas, (100,100))
        draw_buttons()
        draw_palette()

        font = pygame.font.Font(None, 28)
        txt = font.render(f"Brush size: {brush_radius}", True, (0,0,0))
        screen.blit(txt, (550, 370))
        hint = font.render("Press ENTER when done", True, (60,60,60))
        screen.blit(hint, (550, 450))

        pygame.display.flip()
        clock.tick(60)

    filename = f"{player_name}_drawing.png"
    pygame.image.save(canvas, filename)
    return filename

def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Memory Drawing Game")

    refs = load_reference_images(IMAGE_DIR)
    if not refs:
        raise FileNotFoundError(f"No images in '{IMAGE_DIR}'")

    ref = random.choice(refs)
    show_message(screen, "Get Ready!", "Memorize the image...", wait=2)
    show_reference(screen, ref, DISPLAY_TIME)
    show_message(screen, "Now Draw It!", "Player 1 starts!", wait=2)

    drawings = {}
    for player in PLAYERS:
        drawings[player] = drawing_phase(screen, player)

    scores = {p: image_similarity(ref, drawings[p]) for p in PLAYERS}
    winner = max(scores, key=scores.get)

    screen.fill((255,255,255))
    font = pygame.font.Font(None, 60)
    text = font.render(f"Winner: {winner}", True, (0,128,0))
    screen.blit(text, (WINDOW_SIZE[0]//3, WINDOW_SIZE[1]//2 - 30))

    small = pygame.font.Font(None, 36)
    y = WINDOW_SIZE[1]//2 + 40
    for p, s in scores.items():
        t = small.render(f"{p}: {s}", True, (50,50,50))
        screen.blit(t, (WINDOW_SIZE[0]//3, y))
        y += 40

    pygame.display.flip()
    pygame.time.wait(5000)
    pygame.quit()

if __name__ == "__main__":
    main()
