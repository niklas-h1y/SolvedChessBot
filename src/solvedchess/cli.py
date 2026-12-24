"""Command-line interface for SolvedChessBot."""

import argparse

import chess

from .engine import ChessEngine


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a chess position with SolvedChessBot.")
    parser.add_argument("--fen", default=chess.STARTING_FEN, help="Position in FEN notation")
    parser.add_argument("--depth", type=int, default=4, help="Maximum search depth")
    parser.add_argument("--time", type=float, default=None, help="Optional time limit in seconds")
    args = parser.parse_args()

    try:
        board = chess.Board(args.fen)
    except ValueError as exc:
        parser.error(f"invalid FEN: {exc}")

    if not board.is_valid():
        parser.error("FEN describes an invalid chess position")

    result = ChessEngine().choose_move(board, max_depth=args.depth, time_limit=args.time)
    print(f"bestmove: {result.move.uci() if result.move else '(none)'}")
    print(f"score: {result.score} cp (side to move)")
    print(f"completed depth: {result.depth}")
    print(f"nodes: {result.nodes}")
