import chess

from solvedchess.engine import ChessEngine


def test_start_position_returns_legal_move():
    board = chess.Board()
    result = ChessEngine().choose_move(board, max_depth=1)
    assert result.move in board.legal_moves
    assert result.depth == 1
    assert result.nodes > 0


def test_checkmate_position_has_no_move():
    board = chess.Board("7k/6Q1/6K1/8/8/8/8/8 b - - 0 1")
    result = ChessEngine().choose_move(board, max_depth=2)
    assert result.move is None


def test_engine_does_not_mutate_input_board():
    board = chess.Board()
    before = board.fen()
    ChessEngine().choose_move(board, max_depth=2)
    assert board.fen() == before


def test_finds_mate_in_one():
    board = chess.Board("7k/5Q2/6K1/8/8/8/8/8 w - - 0 1")
    result = ChessEngine().choose_move(board, max_depth=2)
    assert result.move is not None
    board.push(result.move)
    assert board.is_checkmate()
