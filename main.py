import pygame
from checkers.constants import WIDTH, HEIGHT, SQUARE_SIZE , RED , WHITE
from checkers.game import Game
from minimax.algorithm import minimax

FPS = 60
TURN_TIME_LIMIT = 30


def get_row_col_from_mouse(pos):
    x, y = pos
    row = y // SQUARE_SIZE
    col = x // SQUARE_SIZE
    return row, col


def main():
    pygame.init()
    pygame.font.init()

    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('Checkers')

    run = True
    clock = pygame.time.Clock()
    game = Game(win)
    font = pygame.font.SysFont('arial', 30)
    banner_font = pygame.font.SysFont('arial', 48)
    start_time = pygame.time.get_ticks()
    winner = None

    while run:
        clock.tick(FPS)

        if winner is None:
            winner = game.winner()
            if winner is not None:
                winner_name = "White" if winner == WHITE else "Red"
                print(f"Game over! {winner_name} wins.")

        elapsed_time = (pygame.time.get_ticks() - start_time) / 1000
        remaining_time = max(0, TURN_TIME_LIMIT - int(elapsed_time))

        if winner is None and remaining_time <= 0:
            print("Time's up! Switching turns.")
            game.change_turn()
            start_time = pygame.time.get_ticks()

        if winner is None and game.turn == WHITE:
            value, new_board = minimax(game.get_board(), 4, WHITE, game)
            if new_board is None:
                print("No valid moves for AI.")
                winner = RED
            else:
                game.ai_move(new_board)
            start_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                game.reset()
                winner = None
                start_time = pygame.time.get_ticks()

            if winner is None and event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                row, col = get_row_col_from_mouse(pos)
                previous_turn = game.turn
                game.select(row, col)
                if game.turn != previous_turn:
                    start_time = pygame.time.get_ticks()

        game.update()

        timer_text = font.render(f"Time: {remaining_time}", True, (0, 0, 0))
        win.blit(timer_text, (10, 10))

        if winner is not None:
            winner_name = "White" if winner == WHITE else "Red"
            overlay = banner_font.render(f"{winner_name} Wins! (Press R)", True, (0, 0, 0))
            rect = overlay.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            pygame.draw.rect(win, (255, 255, 255), rect.inflate(32, 20))
            pygame.draw.rect(win, (0, 0, 0), rect.inflate(32, 20), 2)
            win.blit(overlay, rect)

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()

