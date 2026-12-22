import pygame
import json

from classes.ui import Button
from classes.state import GameState

pygame.init()

W, H = 900, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Space Defender")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)
big_font = pygame.font.SysFont(None, 70)

MENU, DIFFICULTY, PLAY, PAUSE, GAMEOVER, RECORDS = range(6)
state = MENU
game = None

# меню
title_font = pygame.font.SysFont(None, 80)
btn_play    = Button((W // 2 - 110, 200, 220, 50), "Играть")
btn_records = Button((W // 2 - 110, 270, 220, 50), "Рекорды")
btn_quit    = Button((W // 2 - 110, 340, 220, 50), "Выход", (120, 60, 60))

btn_easy   = Button((W // 2 - 110, 200, 220, 50), "Лёгкая", (60, 130, 60))
btn_normal = Button((W // 2 - 110, 270, 220, 50), "Средняя", (200, 160, 40))
btn_hard   = Button((W // 2 - 110, 340, 220, 50), "Сложная", (150, 60, 60))

btn_resume   = Button((W // 2 - 110, 270, 220, 50), "Продолжить")
btn_to_menu  = Button((W // 2 - 110, 340, 220, 50), "В меню")

btn_restart  = Button((W // 2 - 110, 300, 220, 50), "Заново")
btn_records2 = Button((W // 2 - 110, 370, 220, 50), "Рекорды")
btn_menu     = Button((W // 2 - 110, 440, 220, 50), "В меню")

btn_back = Button((20, 20, 120, 40), "Назад")


def all_buttons():
    return [btn_play, btn_records, btn_quit, btn_easy, btn_normal, btn_hard,
            btn_resume, btn_to_menu, btn_restart, btn_records2, btn_menu, btn_back]


def load_records():
    try:
        with open("records.json", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def start_game(difficulty):
    global game, state
    game = GameState(W, H, difficulty)
    state = PLAY


running = True
while running:
    mouse = pygame.mouse.get_pos()
    for b in all_buttons():
        b.check_hover(mouse)

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False

        if state == MENU:
            if btn_play.clicked(e):
                state = DIFFICULTY
            elif btn_records.clicked(e):
                state = RECORDS
            elif btn_quit.clicked(e):
                running = False

        elif state == DIFFICULTY:
            if btn_easy.clicked(e):
                start_game("easy")
            elif btn_normal.clicked(e):
                start_game("normal")
            elif btn_hard.clicked(e):
                start_game("hard")
            elif btn_back.clicked(e):
                state = MENU

        elif state == PLAY:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                state = PAUSE
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_p:
                state = PAUSE
            else:
                game.handle_event(e)

        elif state == PAUSE:
            if btn_resume.clicked(e):
                state = PLAY
            elif btn_to_menu.clicked(e):
                state = MENU

        elif state == GAMEOVER:
            if btn_restart.clicked(e):
                start_game(game.difficulty)
            elif btn_records2.clicked(e):
                state = RECORDS
            elif btn_menu.clicked(e):
                state = MENU

        elif state == RECORDS:
            if btn_back.clicked(e):
                state = MENU if game is None else GAMEOVER

    # обновление
    if state == PLAY:
        keys = pygame.key.get_pressed()
        dead = game.update(keys)
        if dead:
            game.save_record()
            state = GAMEOVER

    # отрисовка
    screen.fill((15, 15, 30))

    if state == MENU:
        title = title_font.render("SPACE DEFENDER", True, (0, 200, 255))
        screen.blit(title, (W // 2 - title.get_width() // 2, 80))
        btn_play.draw(screen)
        btn_records.draw(screen)
        btn_quit.draw(screen)

    elif state == DIFFICULTY:
        t = big_font.render("Выберите сложность", True, (255, 255, 255))
        screen.blit(t, (W // 2 - t.get_width() // 2, 80))
        btn_easy.draw(screen)
        btn_normal.draw(screen)
        btn_hard.draw(screen)
        btn_back.draw(screen)

    elif state == PLAY:
        game.draw(screen)

    elif state == PAUSE:
        game.draw(screen)
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 150))
        screen.blit(dim, (0, 0))
        t = big_font.render("ПАУЗА", True, (255, 255, 255))
        screen.blit(t, (W // 2 - t.get_width() // 2, 150))
        btn_resume.draw(screen)
        btn_to_menu.draw(screen)

    elif state == GAMEOVER:
        t = big_font.render("GAME OVER", True, (255, 60, 60))
        screen.blit(t, (W // 2 - t.get_width() // 2, 120))
        s = font.render(f"Ваш счёт: {game.score}", True, (255, 255, 255))
        screen.blit(s, (W // 2 - s.get_width() // 2, 220))
        btn_restart.draw(screen)
        btn_records2.draw(screen)
        btn_menu.draw(screen)

    elif state == RECORDS:
        t = big_font.render("РЕКОРДЫ", True, (255, 200, 0))
        screen.blit(t, (W // 2 - t.get_width() // 2, 60))
        records = load_records()
        if not records:
            e = font.render("Пусто", True, (200, 200, 200))
            screen.blit(e, (W // 2 - e.get_width() // 2, 200))
        else:
            for i, r in enumerate(records):
                diff_name = {"easy": "Лёгкая", "normal": "Средняя", "hard": "Сложная"}[r["difficulty"]]
                line = f"{i + 1}. {r['score']} очков — {diff_name}"
                c = (255, 215, 0) if i == 0 else (220, 220, 220)
                screen.blit(font.render(line, True, c), (W // 2 - 150, 150 + i * 34))
        btn_back.draw(screen)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()