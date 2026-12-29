# board.py

import pygame
from .constants import (
    RED,
    WHITE,
    SQUARE_SIZE,
    EMPTY,
    ROWS,
    COLS,
    LIGHT_SQUARE,
    DARK_SQUARE,
)
from .piece import Piece


class Board:
    def __init__(self):
        self.board = []
        self.red_left = self.white_left = 12
        self.red_kings = self.white_kings = 0
        self.create_board()

    def draw_squares(self, win):
        win.fill(LIGHT_SQUARE)
        for row in range(ROWS):
            for col in range((row + 1) % 2, COLS, 2):
                pygame.draw.rect(
                    win,
                    DARK_SQUARE,
                    (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE),
                )

    def evaluate(self):
        material = (self.white_left - self.red_left) + 0.5 * (self.white_kings - self.red_kings)
        # Small positional tie-breaker encourages advancement & center control
        position = 0.0
        for row in self.board:
            for piece in row:
                if piece is EMPTY:
                    continue
                center_bonus = 0.02 * (3.5 - abs(piece.col - 3.5))
                if piece.color == WHITE:
                    advancement = 0.0 if piece.king else 0.04 * piece.row
                    position += advancement + center_bonus
                else:
                    advancement = 0.0 if piece.king else 0.04 * (ROWS - 1 - piece.row)
                    position -= advancement + center_bonus
        return material + position

    def in_bounds(self, row, col):
        return 0 <= row < ROWS and 0 <= col < COLS

    def get_all_pieces(self, color):
        pieces = []
        for row in self.board:
            for piece in row:
                if piece is not EMPTY and piece.color == color:
                    pieces.append(piece)
        return pieces

    def move(self, piece, row, col):
        if not (piece.row == row and piece.col == col):
            self.board[piece.row][piece.col], self.board[row][col] = (
                self.board[row][col],
                self.board[piece.row][piece.col],
            )
            piece.move(row, col)

        # Promote only once when a non-king reaches the opponent's back row
        if not piece.king:
            if piece.color == WHITE and row == ROWS - 1:
                piece.make_king()
                self.white_kings += 1
            elif piece.color == RED and row == 0:
                piece.make_king()
                self.red_kings += 1

    def get_piece(self, row, col):
        if not self.in_bounds(row, col):
            return EMPTY
        return self.board[row][col]

    def create_board(self):
        self.board = []
        for row in range(ROWS):
            self.board.append([])
            for col in range(COLS):
                if col % 2 == ((row + 1) % 2):
                    if row < 3:
                        self.board[row].append(Piece(row, col, WHITE))
                    elif row > 4:
                        self.board[row].append(Piece(row, col, RED))
                    else:
                        self.board[row].append(EMPTY)
                else:
                    self.board[row].append(EMPTY)

    def draw(self, win):
        self.draw_squares(win)
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece is not EMPTY:
                    piece.draw(win)

    def remove(self, pieces):
        for piece in pieces:
            if piece is EMPTY:
                continue
            target = self.board[piece.row][piece.col]
            if target is EMPTY:
                continue
            self.board[piece.row][piece.col] = EMPTY
            if target.color == RED:
                self.red_left = max(0, self.red_left - 1)
                if target.king:
                    self.red_kings = max(0, self.red_kings - 1)
            else:
                self.white_left = max(0, self.white_left - 1)
                if target.king:
                    self.white_kings = max(0, self.white_kings - 1)

    def has_valid_moves(self, color):
        for piece in self.get_all_pieces(color):
            if self.get_valid_moves(piece):
                return True
        return False

    def has_captures(self, color):
        for piece in self.get_all_pieces(color):
            if self._get_jump_moves(piece):
                return True
        return False

    def get_capture_pieces(self, color):
        return [p for p in self.get_all_pieces(color) if self._get_jump_moves(p)]

    def winner(self, turn=None):
        if self.red_left <= 0:
            return WHITE
        if self.white_left <= 0:
            return RED
        if turn is not None and not self.has_valid_moves(turn):
            return WHITE if turn == RED else RED
        return None

    def get_state_key(self, turn):
        rows = []
        for row in self.board:
            rows.append(
                tuple(
                    None if p is EMPTY else (p.color, p.king)
                    for p in row
                )
            )
        return (turn, tuple(rows))

    def _get_directions(self, piece):
        if piece.king:
            return [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        if piece.color == RED:
            return [(-1, -1), (-1, 1)]
        return [(1, -1), (1, 1)]

    def _get_jump_moves(self, piece):
        jumps = {}
        origin = (piece.row, piece.col)
        directions = self._get_directions(piece)

        def dfs(r, c, captured, captured_coords):
            found_followup = False
            for dr, dc in directions:
                mid_r, mid_c = r + dr, c + dc
                land_r, land_c = r + 2 * dr, c + 2 * dc
                if not (self.in_bounds(mid_r, mid_c) and self.in_bounds(land_r, land_c)):
                    continue
                if (mid_r, mid_c) in captured_coords:
                    continue

                mid_piece = self.board[mid_r][mid_c]
                if mid_piece is EMPTY or mid_piece.color == piece.color:
                    continue

                land_piece = self.board[land_r][land_c]
                # Origin square is vacated when the piece starts jumping
                if land_piece is not EMPTY and (land_r, land_c) != origin:
                    continue

                found_followup = True
                next_captured = captured + [mid_piece]
                next_coords = captured_coords | {(mid_r, mid_c)}

                # In English Draughts, crowning ends a non-king's turn immediately
                crowned = (
                    not piece.king
                    and (
                        (piece.color == RED and land_r == 0)
                        or (piece.color == WHITE and land_r == ROWS - 1)
                    )
                )

                if crowned:
                    prev = jumps.get((land_r, land_c))
                    if prev is None or len(next_captured) > len(prev):
                        jumps[(land_r, land_c)] = next_captured
                else:
                    deeper = dfs(land_r, land_c, next_captured, next_coords)
                    if not deeper:
                        prev = jumps.get((land_r, land_c))
                        if prev is None or len(next_captured) > len(prev):
                            jumps[(land_r, land_c)] = next_captured

            return found_followup

        dfs(piece.row, piece.col, [], set())
        return jumps

    def _get_simple_moves(self, piece):
        moves = {}
        for dr, dc in self._get_directions(piece):
            new_r, new_c = piece.row + dr, piece.col + dc
            if self.in_bounds(new_r, new_c) and self.board[new_r][new_c] is EMPTY:
                moves[(new_r, new_c)] = []
        return moves

    def get_valid_moves(self, piece):
        if piece is EMPTY:
            return {}
        jumps = self._get_jump_moves(piece)
        if jumps:
            return jumps
        return self._get_simple_moves(piece)

    def get_legal_moves(self, piece):
        if piece is EMPTY:
            return {}
        if self.has_captures(piece.color):
            return self._get_jump_moves(piece)
        return self._get_simple_moves(piece)


