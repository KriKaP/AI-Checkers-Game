from copy import deepcopy
from checkers.constants import RED, WHITE

WIN_SCORE = 10000


def minimax(position, depth, max_player, game=None, alpha=float('-inf'), beta=float('inf')):
    current_turn = WHITE if max_player else RED
    win = position.winner(current_turn)
    if win is not None:
        if win == WHITE:
            return WIN_SCORE + depth, position
        return -WIN_SCORE - depth, position

    if depth == 0:
        return position.evaluate(), position

    moves = get_all_moves(position, current_turn, game)
    if not moves:
        return (-WIN_SCORE - depth if max_player else WIN_SCORE + depth), position

    if max_player:
        max_eval = float('-inf')
        best_move = None
        for move in moves:
            evaluation = minimax(move, depth - 1, False, game, alpha, beta)[0]
            if evaluation > max_eval or best_move is None:
                max_eval = evaluation
                best_move = move
            alpha = max(alpha, max_eval)
            if beta <= alpha:
                break
        return max_eval, best_move

    min_eval = float('inf')
    best_move = None
    for move in moves:
        evaluation = minimax(move, depth - 1, True, game, alpha, beta)[0]
        if evaluation < min_eval or best_move is None:
            min_eval = evaluation
            best_move = move
        beta = min(beta, min_eval)
        if beta <= alpha:
            break
    return min_eval, best_move


def simulate_move(piece, move, board, game, skip):
    board.move(piece, move[0], move[1])
    if skip:
        board.remove(skip)
    return board


def get_all_moves(board, color, game=None):
    moves = []
    must_capture = board.has_captures(color)

    for piece in board.get_all_pieces(color):
        valid_moves = board.get_legal_moves(piece) if must_capture else board.get_valid_moves(piece)
        for move, skipped in valid_moves.items():
            temp_board = deepcopy(board)
            temp_piece = temp_board.get_piece(piece.row, piece.col)
            temp_skip = [temp_board.get_piece(p.row, p.col) for p in skipped]
            new_board = simulate_move(temp_piece, move, temp_board, game, temp_skip)
            moves.append((len(skipped), new_board))

    # Move ordering: explore captures first to maximize alpha-beta pruning
    moves.sort(key=lambda item: item[0], reverse=True)
    return [board_state for _, board_state in moves]

