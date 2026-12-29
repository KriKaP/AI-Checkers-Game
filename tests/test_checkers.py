import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

pygame.init()
pygame.display.set_mode((1, 1))

from checkers.board import Board
from checkers.constants import (
    DARK_SQUARE,
    EMPTY,
    HEIGHT,
    LIGHT_SQUARE,
    RED,
    SQUARE_SIZE,
    WHITE,
    WIDTH,
)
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

    def _place(self, board, row, col, color, king=False):
        piece = Piece(row, col, color)
        if king:
            piece.make_king()
        board.board[row][col] = piece
        if color == RED:
            board.red_left += 1
            if king:
                board.red_kings += 1
        else:
            board.white_left += 1
            if king:
                board.white_kings += 1
        return piece

    def test_initial_piece_counts_and_parity(self):
        board = Board()
        self.assertEqual(board.red_left, 12)
        self.assertEqual(board.white_left, 12)
        self.assertEqual(len(board.get_all_pieces(RED)), 12)
        self.assertEqual(len(board.get_all_pieces(WHITE)), 12)
        for row in range(8):
            for col in range(8):
                piece = board.get_piece(row, col)
                if piece is not EMPTY:
                    self.assertEqual((row + col) % 2, 1)

    def test_draw_squares_parity_matches_pieces(self):
        board = Board()
        surface = pygame.Surface((WIDTH, HEIGHT))
        board.draw_squares(surface)
        self.assertEqual(
            surface.get_at((1 * SQUARE_SIZE + 5, 0 * SQUARE_SIZE + 5))[:3],
            DARK_SQUARE,
        )
        self.assertEqual(
            surface.get_at((0 * SQUARE_SIZE + 5, 0 * SQUARE_SIZE + 5))[:3],
            LIGHT_SQUARE,
        )

    def test_king_counting_promotion_and_capture(self):
        board = self._empty_board()
        red = self._place(board, 1, 0, RED)
        white = self._place(board, 6, 1, WHITE)

        board.move(red, 0, 1)
        self.assertTrue(red.king)
        self.assertEqual(board.red_kings, 1)

        # Moving an already-crowned king to either back row must not double count.
        board.move(red, 1, 2)
        board.move(red, 0, 3)
        board.move(red, 7, 4)
        self.assertEqual(board.red_kings, 1)

        board.move(white, 7, 0)
        self.assertTrue(white.king)
        self.assertEqual(board.white_kings, 1)
        board.move(white, 0, 5)
        self.assertEqual(board.white_kings, 1)

        # Duplicate removal must be idempotent.
        board.remove([red, red])
        self.assertEqual(board.red_left, 0)
        self.assertEqual(board.red_kings, 0)

    def test_red_double_jump_to_row_zero(self):
        board = self._empty_board()
        red = self._place(board, 4, 3, RED)
        self._place(board, 3, 2, WHITE)
        self._place(board, 1, 2, WHITE)

        moves = board.get_valid_moves(red)
        self.assertIn((0, 3), moves)
        self.assertNotIn((2, 1), moves)
        self.assertEqual(len(moves[(0, 3)]), 2)

    def test_white_double_jump_downward(self):
        board = self._empty_board()
        white = self._place(board, 1, 2, WHITE)
        self._place(board, 2, 3, RED)
        self._place(board, 4, 3, RED)

        moves = board.get_valid_moves(white)
        self.assertIn((5, 2), moves)
        self.assertEqual(len(moves[(5, 2)]), 2)

    def test_red_triple_jump_captures_all_three(self):
        board = self._empty_board()
        red = self._place(board, 6, 1, RED)
        self._place(board, 5, 2, WHITE)
        self._place(board, 3, 2, WHITE)
        self._place(board, 1, 2, WHITE)

        moves = board.get_valid_moves(red)
        self.assertIn((0, 3), moves)
        self.assertEqual(len(moves[(0, 3)]), 3)

    def test_crowning_ends_non_king_jump_turn(self):
        board = self._empty_board()
        red = self._place(board, 2, 1, RED)
        self._place(board, 1, 2, WHITE)
        self._place(board, 1, 4, WHITE)

        moves = board.get_valid_moves(red)
        self.assertIn((0, 3), moves)
        self.assertEqual(len(moves[(0, 3)]), 1)
        self.assertNotIn((2, 5), moves)

    def test_king_direction_changing_multi_jump(self):
        board = self._empty_board()
        king = self._place(board, 4, 1, RED, king=True)
        self._place(board, 3, 2, WHITE)
        self._place(board, 3, 4, WHITE)
        self._place(board, 5, 4, WHITE)

        moves = board.get_valid_moves(king)
        self.assertIn((6, 3), moves)
        self.assertEqual(len(moves[(6, 3)]), 3)

    def test_king_loop_jump_back_to_origin(self):
        board = self._empty_board()
        king = self._place(board, 4, 3, WHITE, king=True)
        self._place(board, 3, 4, RED)
        self._place(board, 1, 4, RED)
        self._place(board, 1, 2, RED)
        self._place(board, 3, 2, RED)

        moves = board.get_valid_moves(king)
        self.assertIn((4, 3), moves)
        self.assertEqual(len(moves[(4, 3)]), 4)

        surface = pygame.Surface((WIDTH, HEIGHT))
        game = Game(surface)
        game.board = board
        game.turn = WHITE
        self.assertFalse(game.select(4, 3))
        self.assertTrue(game.select(4, 3))
        self.assertEqual(game.board.red_left, 0)
        self.assertEqual(game.board.get_piece(4, 3), king)
        self.assertEqual(game.winner(), WHITE)

    def test_has_valid_moves(self):
        board = self._empty_board()
        self._place(board, 7, 0, WHITE)
        self._place(board, 6, 1, RED)
        self._place(board, 5, 2, RED)
        self.assertFalse(board.has_valid_moves(WHITE))
        self.assertTrue(board.has_valid_moves(RED))


class TestMinimaxAndGame(unittest.TestCase):
    def test_color_constants_match_game_constants(self):
        self.assertEqual(algorithm.RED, RED)
        self.assertEqual(algorithm.WHITE, WHITE)

    def test_opening_moves_and_minimax_exactness(self):
        board = Board()
        self.assertEqual(len(algorithm.get_all_moves(board, RED, None)), 7)
        self.assertEqual(len(algorithm.get_all_moves(board, WHITE, None)), 7)

        ab_score, best = algorithm.minimax(board, 3, True, None)
        self.assertIsNotNone(best)

        def plain_minimax(pos, depth, max_p):
            turn = WHITE if max_p else RED
            win = pos.winner(turn)
            if win is not None:
                return algorithm.WIN_SCORE + depth if win == WHITE else -algorithm.WIN_SCORE - depth
            if depth == 0:
                return pos.evaluate()
            moves = algorithm.get_all_moves(pos, turn)
            if not moves:
                return -algorithm.WIN_SCORE - depth if max_p else algorithm.WIN_SCORE + depth
            if max_p:
                return max(plain_minimax(m, depth - 1, False) for m in moves)
            return min(plain_minimax(m, depth - 1, True) for m in moves)

        self.assertAlmostEqual(ab_score, plain_minimax(board, 3, True), places=6)

    def test_minimax_avoids_blunder(self):
        board = Board()
        board.board = [[EMPTY for _ in range(8)] for _ in range(8)]
        board.red_left = 2
        board.white_left = 2
        board.red_kings = 0
        board.white_kings = 0
        board.board[2][1] = Piece(2, 1, WHITE)
        board.board[0][5] = Piece(0, 5, WHITE)
        board.board[4][3] = Piece(4, 3, RED)
        board.board[6][5] = Piece(6, 5, RED)

        _, best = algorithm.minimax(board, 4, True, None)
        self.assertIsNotNone(best)
        self.assertIs(best.get_piece(3, 2), EMPTY)

    def test_minimax_handles_blocked_terminal_position(self):
        board = Board()
        board.board = [[EMPTY for _ in range(8)] for _ in range(8)]
        board.red_left = 2
        board.white_left = 1
        board.board[7][0] = Piece(7, 0, WHITE)
        board.board[6][1] = Piece(6, 1, RED)
        board.board[5][2] = Piece(5, 2, RED)
        score, best = algorithm.minimax(board, 2, True, None)
        self.assertEqual(score, -algorithm.WIN_SCORE - 2)
        self.assertIs(best, board)

    def test_mandatory_capture_enforced(self):
        surface = pygame.Surface((WIDTH, HEIGHT))
        game = Game(surface)
        game.board.board = [[EMPTY for _ in range(8)] for _ in range(8)]
        game.board.red_left = 2
        game.board.white_left = 1
        cap = Piece(5, 2, RED)
        other = Piece(5, 6, RED)
        game.board.board[5][2] = cap
        game.board.board[5][6] = other
        game.board.board[4][3] = Piece(4, 3, WHITE)

        self.assertFalse(game.select(5, 6))
        self.assertIsNone(game.selected)
        self.assertIn("jump", game.status_message.lower())

        self.assertFalse(game.select(5, 2))
        self.assertIs(game.selected, cap)
        self.assertTrue(game.select(3, 4))
        self.assertEqual(game.winner(), RED)

    def test_game_select_returns_true_only_on_move(self):
        surface = pygame.Surface((WIDTH, HEIGHT))
        game = Game(surface)
        self.assertFalse(game.select(5, 0))
        self.assertTrue(game.valid_moves)

        # Clicking an invalid empty square clears stale move indicators.
        self.assertFalse(game.select(3, 3))
        self.assertEqual(game.valid_moves, {})
        self.assertIsNone(game.selected)

        # Out-of-bounds clicks safely return False.
        self.assertFalse(game.select(-1, 0))
        self.assertFalse(game.select(8, 0))

        # Selecting and executing a legal move returns True only on execution.
        self.assertFalse(game.select(5, 0))
        self.assertTrue(game.select(4, 1))
        self.assertEqual(game.turn, WHITE)

    def test_game_change_turn_clears_selected_and_moves(self):
        surface = pygame.Surface((WIDTH, HEIGHT))
        game = Game(surface)
        game.select(5, 0)
        game.change_turn()
        self.assertIsNone(game.selected)
        self.assertEqual(game.valid_moves, {})
        self.assertEqual(game.turn, WHITE)

    def test_game_draw_detection(self):
        surface = pygame.Surface((WIDTH, HEIGHT))
        game = Game(surface)
        self.assertFalse(game.is_draw())
        game.halfmove_clock = 80
        self.assertTrue(game.is_draw())

        game.reset()
        key = game.board.get_state_key(game.turn)
        game.position_counts[key] = 3
        self.assertTrue(game.is_draw())

    def test_game_winner_detects_no_legal_moves(self):
        surface = pygame.Surface((WIDTH, HEIGHT))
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
