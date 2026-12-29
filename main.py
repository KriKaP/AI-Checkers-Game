import pygame
from checkers.constants import WIDTH, HEIGHT, SQUARE_SIZE, RED, WHITE
from checkers.game import Game
from minimax.algorithm import minimax

FPS = 60
TURN_TIME_LIMIT = 30
AI_DEPTH = 4


def get_row_col_from_mouse(pos):
    x, y = pos
    row = y // SQUARE_SIZE
    col = x // SQUARE_SIZE
    return row, col


def draw_badge(win, text, font, pos, text_color=(255, 255, 255), bg_color=(35, 26, 20, 200)):
    surface = font.render(text, True, text_color)
    padding_x, padding_y = 10, 6
    badge = pygame.Surface(
        (surface.get_width() + padding_x * 2, surface.get_height() + padding_y * 2),
        pygame.SRCALPHA,
    )
    pygame.draw.rect(badge, bg_color, badge.get_rect(), border_radius=8)
    badge.blit(surface, (padding_x, padding_y))
    win.blit(badge, pos)


def draw_end_overlay(win, title, title_font, sub_font):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 140))
    win.blit(overlay, (0, 0))

    title_surf = title_font.render(title, True, (255, 255, 255))
    sub_surf = sub_font.render("Press R to Restart  |  Esc to Quit", True, (235, 225, 210))

    win.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
    win.blit(sub_surf, sub_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 34)))


def main():
    pygame.init()
    pygame.font.init()

    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('Checkers')

    hud_font = pygame.font.SysFont('arial', 19, bold=True)
    status_font = pygame.font.SysFont('arial', 22, bold=True)
    title_font = pygame.font.SysFont('arial', 48, bold=True)
    sub_font = pygame.font.SysFont('arial', 24)

    run = True
    clock = pygame.time.Clock()
    game = Game(win)
    start_time = pygame.time.get_ticks()
    announced_result = None

    while run:
        clock.tick(FPS)

        winner = game.winner()
        draw = winner is None and game.is_draw()
        game_over = winner is not None or draw

        if game_over and announced_result is None:
            if winner == RED:
                announced_result = "Dark Brown (You) Win!"
            elif winner == WHITE:
                announced_result = "White (AI) Wins!"
            else:
                announced_result = "Draw!"
            print(announced_result)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    run = False
                elif event.key == pygame.K_r:
                    game.reset()
                    announced_result = None
                    start_time = pygame.time.get_ticks()
                    winner = None
                    draw = False
                    game_over = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not game_over and game.turn == RED:
                    row, col = get_row_col_from_mouse(event.pos)
                    moved = game.select(row, col)
                    if moved:
                        start_time = pygame.time.get_ticks()

        winner = game.winner()
        draw = winner is None and game.is_draw()
        game_over = winner is not None or draw

        elapsed_time = (pygame.time.get_ticks() - start_time) / 1000
        remaining_time = max(0, TURN_TIME_LIMIT - int(elapsed_time))

        if not game_over and remaining_time <= 0 and game.turn == RED:
            print("Time's up! Switching turns.")
            game.change_turn()
            start_time = pygame.time.get_ticks()

        # Render current frame before running AI search so human moves appear immediately
        game.update()
        if not game_over:
            turn_label = "You" if game.turn == RED else "AI"
            draw_badge(win, f"{remaining_time}s | {turn_label}", hud_font, (8, 8))
            if game.status_message:
                draw_badge(
                    win,
                    game.status_message,
                    status_font,
                    (10, HEIGHT - 46),
                    text_color=(255, 225, 130),
                )
        else:
            if announced_result is None:
                if winner == RED:
                    announced_result = "Dark Brown (You) Win!"
                elif winner == WHITE:
                    announced_result = "White (AI) Wins!"
                else:
                    announced_result = "Draw!"
                print(announced_result)
            draw_end_overlay(win, announced_result, title_font, sub_font)

        pygame.display.update()

        if run and not game_over and game.turn == WHITE:
            _, new_board = minimax(game.get_board(), AI_DEPTH, True, game)
            if new_board is not None:
                game.ai_move(new_board)
            start_time = pygame.time.get_ticks()
            # Discard queued clicks made while the AI was thinking
            pygame.event.clear(pygame.MOUSEBUTTONDOWN)

    pygame.quit()


if __name__ == "__main__":
    main()


