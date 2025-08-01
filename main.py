import pygame
import random
import pyperclip

WIDTH, HEIGHT = 500, 620
pygame.init()
win = pygame.display.set_mode((WIDTH, HEIGHT))

ethos_img = pygame.image.load("ethos.png")
background_img = pygame.image.load("background.png")
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

ROWS, COLS = 10, 10
CELL_SIZE = WIDTH // COLS
MINES_COUNT = 15
pygame.display.set_caption("EthOS Minefield")

# Renkler ve fontlar
BG_COLOR = (20, 20, 30)
DARK_SHADE = (30, 30, 40)
SAFE_COLOR = (0, 180, 100)
MINE_COLOR = (255, 50, 50)
TEXT_COLOR = (255, 255, 255)
PANEL_COLOR = (30, 30, 45)
BUTTON_COLOR = (50, 100, 200)
BUTTON_HOVER = (70, 130, 255)
COPY_BTN_COLOR = (100, 200, 100)
COPY_BTN_HOVER = (120, 230, 120)

font = pygame.font.SysFont("consolas", 20)
big_font = pygame.font.SysFont("consolas", 30)

click_sound = pygame.mixer.Sound("sounds/click.mp3")
rekt_sound = pygame.mixer.Sound("sounds/renkt.mp3")
code_sound = pygame.mixer.Sound("sounds/code.mp3")

ethos_img = pygame.image.load("ethos.png")
mine_img = pygame.image.load("mine.png")
ethos_img = pygame.transform.scale(ethos_img, (CELL_SIZE - 10, CELL_SIZE - 10))
mine_img = pygame.transform.scale(mine_img, (CELL_SIZE - 10, CELL_SIZE - 10))

# Oyun durumu
mines = set(random.sample(range(ROWS * COLS), MINES_COUNT))
revealed = set()
game_over = False
win_game = False
generated_code = ""
win_count = 0
code_ready = False
correct_count = 0

# Popup ve kopyalama mesajı
show_code_popup = False
copy_button_rect = None
copy_message = ""
copy_message_timer = 0

popup_w, popup_h = 380, 160
popup_x = WIDTH // 2 - popup_w // 2
popup_y = HEIGHT // 2 - popup_h // 2
popup_rect = pygame.Rect(popup_x, popup_y, popup_w, popup_h)

def draw_3d_cell(x, y, is_pressed=False, color=None):
    rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
    if is_pressed:
        pygame.draw.rect(win, color, rect)
    else:
        pygame.draw.rect(win, DARK_SHADE, rect)
        pygame.draw.line(win, (70, 70, 90), (x, y), (x + CELL_SIZE, y), 2)
        pygame.draw.line(win, (70, 70, 90), (x, y), (x, y + CELL_SIZE), 2)
        pygame.draw.line(win, (10, 10, 10), (x, y + CELL_SIZE), (x + CELL_SIZE, y + CELL_SIZE), 2)
        pygame.draw.line(win, (10, 10, 10), (x + CELL_SIZE, y), (x + CELL_SIZE, y + CELL_SIZE), 2)

def draw_text(text, x, y, size="small", color=TEXT_COLOR):
    f = font if size == "small" else big_font
    txt = f.render(text, True, color)
    win.blit(txt, (x, y))

def draw_button(text, x, y, width, height, active=True, color=BUTTON_COLOR, hover_color=BUTTON_HOVER):
    rect = pygame.Rect(x, y, width, height)
    mouse_pos = pygame.mouse.get_pos()
    c = hover_color if rect.collidepoint(mouse_pos) and active else color if active else (80, 80, 80)
    pygame.draw.rect(win, c, rect, border_radius=6)
    draw_text(text, x + 10, y + 8)
    return rect

def generate_code():
    return "AIR-" + ''.join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ123456789", k=6))

def reset_game():
    global mines, revealed, game_over, win_game, generated_code, code_ready, correct_count, show_code_popup, copy_message
    mines = set(random.sample(range(ROWS * COLS), MINES_COUNT))
    revealed = set()
    game_over = False
    win_game = False
    generated_code = ""
    code_ready = False
    correct_count = 0
    show_code_popup = False
    copy_message = ""

running = True
while running:
    win.blit(background_img, (0, 0))
    draw_text("EthOS Minefield", WIDTH // 3 - 60, 10, "big")

    for row in range(ROWS):
        for col in range(COLS):
            idx = row * COLS + col
            x = col * CELL_SIZE
            y = 50 + row * CELL_SIZE
            # Hücreleri çiz
            for row in range(ROWS):
                for col in range(COLS):
                    idx = row * COLS + col
                    x = col * CELL_SIZE
                    y = 50 + row * CELL_SIZE
                    if idx in revealed:
                        if idx in mines:
                            draw_3d_cell(x, y, True, MINE_COLOR)
                            win.blit(mine_img, (x + 5, y + 5))
                        else:
                            draw_3d_cell(x, y, True, SAFE_COLOR)
                            win.blit(ethos_img, (x + 5, y + 5))  # EthOS logosu geri eklendi
                    else:
                        draw_3d_cell(x, y)

    pygame.draw.rect(win, PANEL_COLOR, (0, HEIGHT - 70, WIDTH, 70))
    draw_text(f"Correct   {correct_count}", 120, HEIGHT - 55)
    win.blit(ethos_img, (10, HEIGHT - 60))

    code_btn_active = correct_count >= 10 and not show_code_popup
    code_button = draw_button("GET CODE", WIDTH // 2 - 160, HEIGHT - 60, 120, 40, code_btn_active)
    restart_button = draw_button("RESTART", WIDTH // 2 + 40, HEIGHT - 60, 120, 40)

    if show_code_popup:
        pygame.draw.rect(win, (40, 40, 60), popup_rect, border_radius=12)
        pygame.draw.rect(win, (150, 150, 220), popup_rect, 3, border_radius=12)

        draw_text("Welcome!", popup_x + 20, popup_y + 15, "big", (200, 200, 255))
        draw_text("You earned a code:", popup_x + 20, popup_y + 60, "small", (220, 220, 255))

        code_text = big_font.render(generated_code, True, (255, 255, 255))
        win.blit(code_text, (popup_x + 20, popup_y + 90))

        copy_button_rect = pygame.Rect(popup_x + popup_w - 120, popup_y + 85, 80, 40)
        mouse_pos = pygame.mouse.get_pos()
        copy_btn_color = COPY_BTN_HOVER if copy_button_rect.collidepoint(mouse_pos) else COPY_BTN_COLOR
        pygame.draw.rect(win, copy_btn_color, copy_button_rect, border_radius=6)
        draw_text("Copy", popup_x + popup_w - 100, popup_y + 95, "small", (255, 255, 255))

        if copy_message:
            elapsed = pygame.time.get_ticks() - copy_message_timer
            if elapsed < 2000:
                draw_text(copy_message, popup_x + 30, popup_y + popup_h - 30, "small", (200, 255, 200))
            else:
                copy_message = ""
    else:
        copy_button_rect = None

    pygame.display.update()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()

            if show_code_popup:
                if copy_button_rect and copy_button_rect.collidepoint(mx, my):
                    pyperclip.copy(generated_code)
                    copy_message = "Code copied to clipboard!"
                    copy_message_timer = pygame.time.get_ticks()
                elif not popup_rect.collidepoint(mx, my):
                    show_code_popup = False
                    reset_game()

            elif code_button.collidepoint(mx, my) and code_btn_active:
                generated_code = generate_code()
                code_ready = True
                show_code_popup = True
                code_sound.play()

            elif restart_button.collidepoint(mx, my):
                reset_game()

            elif not game_over and not win_game and 50 < my < HEIGHT - 70:
                col = mx // CELL_SIZE
                row = (my - 50) // CELL_SIZE
                if col >= COLS or row >= ROWS:
                    continue
                idx = row * COLS + col
                if idx not in revealed:
                    revealed.add(idx)
                    if idx in mines:
                        rekt_sound.play()
                        game_over = True
                    else:
                        correct_count += 1
                        click_sound.play()

pygame.quit()
