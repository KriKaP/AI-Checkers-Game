import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

pygame.init()
pygame.display.set_mode((1, 1))

from checkers.board import Board
from checkers.constants import EMPTY, RED, WHITE
from checkers.game import Game
from checkers.piece import Piece
from minimax import algorithm


class TestBoard(unittest.TestCase):
    def _empty_board(self):
        board = Board()
        board.board = [[EMPTY for _ in range(8)] for _ in range(8)]
        board.red_left = 0
        board.white_left = 0
        board.red_kings = 0
        board.white_kings = 0
        return board

    def test_initial_piece_counts(self):
        board = Board()
        self.assertEqual(board.red_left, 12)
        self.assertEqual(board.white_left, 12)
        self.assertEqual(len(board.get_all_pieces(RED)), 12)
        self.assertEqual(len(board.get_all_pieces(WHITE)), 12)

    def test_king_counting_promotion_and_capture(self):
        board = self._empty_board()
        board.red_left = 1
        red = Piece(1, 0, RED)
        board.board[1][0] = red

        board.move(red, 0, 1)
        self.assertTrue(red.king)
        self.assertEqual(board.red_kings, 1)

        # Returning to the back row must not increment red_kings again.
        board.move(red, 1, 2)
        board.move(red, 0, 3)
        self.assertEqual(board.red_kings, 1)

        board.remove([red])
        self.assertEqual(board.red_left, 0)
        self.assertEqual(board.red_kings, 0)

    def test_red_double_jump_to_row_zero(self):
        board = self._empty_board()
        red = Piece(4, 3, RED)
        w1 = Piece(3, 2, WHITE)
        w2 = Piece(1, 2, WHITE)
        board.board[4][3] = red
        board.board[3][2] = w1
        board.board[1][2] = w2

        moves = board.get_valid_moves(red)
        self.assertIn((0, 3), moves)
        self.assertEqual(len(moves[(0, 3)]), 2)

    def test_white_double_jump_downward(self):
        board = self._empty_board()
        white = Piece(1, 2, WHITE)
        r1 = Piece(2, 3, RED)
        r2 = Piece(4, 3, RED)
        board.board[1][2] = white
        board.board[2][3] = r1
        board.board[4][3] = r2

        moves = board.get_valid_moves(white)
        self.assertIn((5, 2), moves)
        self.assertEqual(len(moves[(5, 2)]), 2)

    def test_red_triple_jump_captures_all_three(self):
        board = self._empty_board()
        red = Piece(6, 1, RED)
        w1 = Piece(5, 2, WHITE)
        w2 = Piece(3, 2, WHITE)
        w3 = Piece(1, 2, WHITE)
        board.board[6][1] = red
        board.board[5][2] = w1
        board.board[3][2] = w2
        board.board[1][2] = w3

        moves = board.get_valid_moves(red)
        self.assertIn((0, 3), moves)
        self.assertEqual(len(moves[(0, 3)]), 3)

    def test_has_valid_moves(self):
        board = self._empty_board()
        board.white_left = 1
        board.red_left = 2
        board.board[7][0] = Piece(7, 0, WHITE)
        board.board[6][1] = Piece(6, 1, RED)
        board.board[5][2] = Piece(5, 2, RED)
        self.assertFalse(board.has_valid_moves(WHITE))
        self.assertTrue(board.has_valid_moves(RED))


class TestMinimaxAndGame(unittest.TestCase):
    def test_color_constants_match_game_constants(self):
        self.assertEqual(algorithm.RED, RED)
        self.assertEqual(algorithm.WHITE, WHITE)

    def test_opening_moves_and_minimax(self):
        board = Board()
        self.assertEqual(len(algorithm.get_all_moves(board, RED, None)), 7)
        self.assertEqual(len(algorithm.get_all_moves(board, WHITE, None)), 7)

        score, best = algorithm.minimax(board, 3, True, None)
        self.assertIsNotNone(best)
        self.assertEqual(score, 0.0)

    def test_minimax_returns_none_when_blocked(self):
        board = Board()
        board.board = [[EMPTY for _ in range(8)] for _ in range(8)]
        board.red_left = 2
        board.white_left = 1
        board.board[7][0] = Piece(7, 0, WHITE)
        board.board[6][1] = Piece(6, 1, RED)
        board.board[5][2] = Piece(5, 2, RED)
        _, best = algorithm.minimax(board, 2, True, None)
        self.assertIsNone(best)

    def test_game_select_clears_highlights_and_checks_bounds(self):
        surface = pygame.Surface((800, 800))
        game = Game(surface)
        self.assertTrue(game.select(5, 0))
        self.assertTrue(game.valid_moves)

        # Clicking an invalid empty square clears stale move indicators.
        self.assertFalse(game.select(3, 3))
        self.assertEqual(game.valid_moves, {})
        self.assertIsNone(game.selected)

        # Out-of-bounds clicks safely return False.
        self.assertFalse(game.select(-1, 0))
        self.assertFalse(game.select(8, 0))

    def test_game_winner_detects_no_legal_moves(self):
        surface = pygame.Surface((800, 800))
        game = Game(surface)
        game.board.board = [[EMPTY for _ in range(8)] for _ in range(8)]
        game.board.red_left = 2
        game.board.white_left = 1
        game.board.board[7][0] = Piece(7, 0, WHITE)
        game.board.board[6][1] = Piece(6, 1, RED)
        game.board.board[5][2] = Piece(5, 2, RED)
        game.turn = WHITE
        self.assertEqual(game.winner(), RED)


if __name__ == "__main__":
    unittest.main()
