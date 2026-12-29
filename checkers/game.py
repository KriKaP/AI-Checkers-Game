# game.py

import pygame
from .constants import RED, WHITE, BLUE, HIGHLIGHT, SQUARE_SIZE, EMPTY
from .board import Board

DRAW_MOVE_LIMIT = 80  # 40 moves per player without capture or non-king advance


class Game:
    def __init__(self, win):
        self.win = win
        self._init()

    def update(self):
        self.board.draw(self.win)
        self._draw_highlights()
        self.draw_valid_moves(self.valid_moves)

    def _init(self):
        self.selected = None
        self.board = Board()
        self.turn = RED
        self.valid_moves = {}
        self.status_message = ""
        self.halfmove_clock = 0
        self.position_counts = {}
        self._record_position()

    def _record_position(self):
        key = self.board.get_state_key(self.turn)
        self.position_counts[key] = self.position_counts.get(key, 0) + 1

    def is_draw(self):
        if self.halfmove_clock >= DRAW_MOVE_LIMIT:
            return True
        key = self.board.get_state_key(self.turn)
        return self.position_counts.get(key, 0) >= 3

    def winner(self):
        if self.board is None:
            return None
        return self.board.winner(self.turn)

    def reset(self):
        self._init()

    def select(self, row, col):
        if self.winner() is not None or self.is_draw():
            return False

        if not self.board.in_bounds(row, col):
            self.selected = None
            self.valid_moves = {}
            return False

        if self.selected:
            if self._move(row, col):
                return True
            self.selected = None
            self.valid_moves = {}

        piece = self.board.get_piece(row, col)
        if piece is not EMPTY and piece.color == self.turn:
            moves = self.board.get_legal_moves(piece)
            if moves:
                self.selected = piece
                self.valid_moves = moves
                self.status_message = ""
                return False
            if self.board.has_captures(self.turn):
                self.status_message = "Capture available — must jump!"
            else:
                self.status_message = "No legal moves for that piece."

        return False

    def _move(self, row, col):
        if not self.selected or (row, col) not in self.valid_moves:
            return False

        piece = self.board.get_piece(row, col)
        is_origin = row == self.selected.row and col == self.selected.col
        if piece is not EMPTY and not is_origin:
            return False

        was_king = self.selected.king
        skipped = self.valid_moves[(row, col)]
        self.board.move(self.selected, row, col)
        if skipped:
            self.board.remove(skipped)

        if skipped or not was_king:
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1

        self.status_message = ""
        self.selected = None
        self.change_turn()
        self._record_position()
        return True

    def _draw_highlights(self):
        if self.selected is not None:
            pygame.draw.circle(
                self.win,
                HIGHLIGHT,
                (self.selected.x, self.selected.y),
                SQUARE_SIZE // 2 - 8,
                4,
            )
        elif self.turn == RED and self.winner() is None and not self.is_draw():
            capture_pieces = self.board.get_capture_pieces(RED)
            for piece in capture_pieces:
                pygame.draw.circle(
                    self.win,
                    HIGHLIGHT,
                    (piece.x, piece.y),
                    SQUARE_SIZE // 2 - 8,
                    3,
                )

    def draw_valid_moves(self, moves):
        for move in moves:
            row, col = move
            center = (
                col * SQUARE_SIZE + SQUARE_SIZE // 2,
                row * SQUARE_SIZE + SQUARE_SIZE // 2,
            )
            pygame.draw.circle(self.win, BLUE, center, 15)

    def change_turn(self):
        self.valid_moves = {}
        self.selected = None
        self.turn = WHITE if self.turn == RED else RED

    def get_board(self):
        return self.board

    def ai_move(self, board):
        if board is None:
            return False
        captured = board.red_left < self.board.red_left
        # Detect whether a non-king moved by checking if board layout changed only for a king
        non_king_moved = False
        if not captured:
            for r in range(len(board.board)):
                for c in range(len(board.board[r])):
                    old_p = self.board.board[r][c]
                    new_p = board.board[r][c]
                    if (old_p is EMPTY) != (new_p is EMPTY):
                        moved = new_p if new_p is not EMPTY else old_p
                        if moved is not EMPTY and not moved.king:
                            non_king_moved = True
                            break
                if non_king_moved:
                    break

        self.board = board
        if captured or non_king_moved:
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1

        self.status_message = ""
        self.change_turn()
        self._record_position()
        return True

