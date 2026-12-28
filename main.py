import pygame
from checkers.constants import WIDTH, HEIGHT, SQUARE_SIZE , RED , WHITE
from checkers.game import Game
from minimax.algorithm import minimax

FPS = 60
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Checkers')

TURN_TIME_LIMIT = 30  

def get_row_col_from_mouse(pos):
    x, y = pos
    row = y // SQUARE_SIZE
    col = x // SQUARE_SIZE
    return row, col

def main():
    pygame.init()  
    pygame.font.init()  

    run = True
    clock = pygame.time.Clock()
    game = Game(WIN)
    font = pygame.font.SysFont('arial', 30)
    start_time = pygame.time.get_ticks()  

    while run:
        clock.tick(FPS)

       
        elapsed_time = (pygame.time.get_ticks() - start_time) / 1000 
        remaining_time = max(0, TURN_TIME_LIMIT - int(elapsed_time))

        
        if remaining_time <= 0:
            print("⏰ Time's up! Switching turns.")
            game.change_turn()
            start_time = pygame.time.get_ticks()  

        if game.turn == WHITE:
            value, new_board = minimax(game.get_board(), 4, WHITE, game)
            if new_board is None:
                print("No valid moves for AI.")
                game.change_turn()
            else:
                game.ai_move(new_board)
            start_time = pygame.time.get_ticks() 

        if game.winner() != None:
            print(game.winner())
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                row, col = get_row_col_from_mouse(pos)

              
                game.select(row, col)
                start_time = pygame.time.get_ticks()  

        game.update()

        timer_text = font.render(f"Time: {remaining_time}", True, (0, 0, 0))  
        WIN.blit(timer_text, (10, 10))  
        pygame.display.update()  

    pygame.quit()

main()

