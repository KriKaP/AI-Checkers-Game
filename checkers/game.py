# game.py

import pygame
from .constants import RED, WHITE, BLUE, SQUARE_SIZE, EMPTY, ROWS, COLS  # Import EMPTY from constants
from checkers.board import Board

class Game:
    def __init__(self, win):
        self._init()
        self.win = win

    def update(self):
        self.board.draw(self.win)
        self.draw_valid_moves(self.valid_moves)
        pygame.display.update()

    def _init(self):
        self.selected = None
        self.board = Board()  # ✅ Good
        self.turn = RED
        self.valid_moves = {}

    def winner(self):
        if self.board is not None:
            piece_winner = self.board.winner()
            if piece_winner is not None:
                return piece_winner
            if not self.board.has_valid_moves(self.turn):
                return WHITE if self.turn == RED else RED
            return None
        else:
            print("Warning: Board is not initialized")
            return None

    def reset(self):
        self._init()

    def select(self, row, col):
        if not (0 <= row < ROWS and 0 <= col < COLS):
            return False

        if self.selected:
            result = self._move(row, col)
            if not result:
                self.selected = None
                self.valid_moves = {}
                return self.select(row, col)
            return True

        piece = self.board.get_piece(row, col)
        if piece != EMPTY and piece.color == self.turn:  # Using EMPTY here
            self.selected = piece
            self.valid_moves = self.board.get_valid_moves(piece)
            return True

        self.valid_moves = {}
        return False

    def _move(self, row, col):
        piece = self.board.get_piece(row, col)
        if self.selected and piece == EMPTY and (row, col) in self.valid_moves:  # Using EMPTY here
            self.board.move(self.selected, row, col)
            skipped = self.valid_moves[(row, col)]
            if skipped:
                self.board.remove(skipped)
            print(f"Move made. Changing turn...")
            self.change_turn()
            self.selected = None
        else:
            return False
        return True

    def draw_valid_moves(self, moves):
        for move in moves:
            row, col = move
            pygame.draw.circle(self.win, BLUE, (col * SQUARE_SIZE + SQUARE_SIZE // 2, row * SQUARE_SIZE + SQUARE_SIZE // 2), 15)

    def change_turn(self):
        print(f"Changing turn: {self.turn}")
        self.valid_moves = {}
        if self.turn == RED:
            self.turn = WHITE
        else:
            self.turn = RED
        print(f"Turn after change: {self.turn}")

    def get_board(self):
        return self.board
    
    def ai_move(self , board):
        self.board = board
        self.change_turn()
