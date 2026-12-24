"""A small, transparent alpha-beta chess engine.

python-chess is used as the rules/move-generation layer for this first milestone.
The search and evaluation are implemented here so they can be measured and improved.
"""

from __future__ import annotations

from dataclasses import dataclass
from time import monotonic
from typing import Optional

import chess

MATE_SCORE = 100_000
INFINITY = 1_000_000
PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 335,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}


@dataclass(slots=True)
class SearchResult:
    move: Optional[chess.Move]
    score: int
    depth: int
    nodes: int


@dataclass(slots=True)
class TTEntry:
    depth: int
    score: int
    bound: str  # "exact", "lower", or "upper"
    best_move: Optional[chess.Move]


class SearchTimeout(Exception):
    pass


class ChessEngine:
    """Iterative-deepening negamax engine with alpha-beta and quiescence search."""

    def __init__(self) -> None:
        self.nodes = 0
        self.tt: dict[str, TTEntry] = {}
        self.deadline: Optional[float] = None

    def choose_move(
        self, board: chess.Board, max_depth: int = 4, time_limit: Optional[float] = None
    ) -> SearchResult:
        if board.is_game_over(claim_draw=True):
            return SearchResult(None, self._terminal_score(board, 0), 0, 0)
        if max_depth < 1:
            raise ValueError("max_depth must be at least 1")

        self.nodes = 0
        self.tt.clear()
        self.deadline = monotonic() + time_limit if time_limit is not None else None
        fallback = next(iter(board.legal_moves))
        result = SearchResult(fallback, 0, 0, 0)

        for depth in range(1, max_depth + 1):
            try:
                score, move = self._root_search(board, depth)
                if move is not None:
                    result = SearchResult(move, score, depth, self.nodes)
            except SearchTimeout:
                break
        result.nodes = self.nodes
        self.deadline = None
        return result

    def _check_time(self) -> None:
        if self.deadline is not None and monotonic() >= self.deadline:
            raise SearchTimeout

    def _root_search(self, board: chess.Board, depth: int) -> tuple[int, Optional[chess.Move]]:
        alpha, beta = -INFINITY, INFINITY
        best_score, best_move = -INFINITY, None
        tt_move = self.tt.get(self._key(board))
        moves = self._ordered_moves(board, tt_move.best_move if tt_move else None)
        for move in moves:
            board.push(move)
            try:
                score = -self._negamax(board, depth - 1, -beta, -alpha, 1)
            finally:
                board.pop()
            if score > best_score:
                best_score, best_move = score, move
            alpha = max(alpha, score)
        return best_score, best_move

    def _negamax(self, board: chess.Board, depth: int, alpha: int, beta: int, ply: int) -> int:
        self._check_time()
        self.nodes += 1

        if board.is_checkmate():
            return -MATE_SCORE + ply
        if board.is_stalemate() or board.is_insufficient_material() or board.is_fifty_moves() or board.is_repetition(3):
            return 0
        if depth <= 0:
            return self._quiescence(board, alpha, beta, ply)

        key = self._key(board)
        original_alpha, original_beta = alpha, beta
        entry = self.tt.get(key)
        tt_move = entry.best_move if entry else None
        if entry and entry.depth >= depth:
            if entry.bound == "exact":
                return entry.score
            if entry.bound == "lower":
                alpha = max(alpha, entry.score)
            elif entry.bound == "upper":
                beta = min(beta, entry.score)
            if alpha >= beta:
                return entry.score

        best_score, best_move = -INFINITY, None
        for move in self._ordered_moves(board, tt_move):
            board.push(move)
            try:
                score = -self._negamax(board, depth - 1, -beta, -alpha, ply + 1)
            finally:
                board.pop()
            if score > best_score:
                best_score, best_move = score, move
            alpha = max(alpha, score)
            if alpha >= beta:
                break

        bound = "upper" if best_score <= original_alpha else "lower" if best_score >= original_beta else "exact"
        self.tt[key] = TTEntry(depth, best_score, bound, best_move)
        return best_score

    def _quiescence(self, board: chess.Board, alpha: int, beta: int, ply: int) -> int:
        self._check_time()
        self.nodes += 1
        if board.is_checkmate():
            return -MATE_SCORE + ply
        if board.is_stalemate() or board.is_insufficient_material() or board.is_fifty_moves() or board.is_repetition(3):
            return 0

        in_check = board.is_check()
        stand_pat = -INFINITY if in_check else self.evaluate(board)
        if not in_check:
            if stand_pat >= beta:
                return beta
            alpha = max(alpha, stand_pat)

        # When in check, every legal evasion must be considered; otherwise captures/promotions.
        moves = list(board.legal_moves) if in_check else list(board.generate_legal_captures())
        if not in_check:
            moves.extend(m for m in board.legal_moves if m.promotion)
        for move in sorted(set(moves), key=lambda m: self._move_order_score(board, m), reverse=True):
            board.push(move)
            try:
                score = -self._quiescence(board, -beta, -alpha, ply + 1)
            finally:
                board.pop()
            if score >= beta:
                return beta
            alpha = max(alpha, score)
        return alpha

    def evaluate(self, board: chess.Board) -> int:
        """Return a centipawn evaluation from the side-to-move perspective."""
        score = 0
        for piece_type, value in PIECE_VALUES.items():
            score += len(board.pieces(piece_type, chess.WHITE)) * value
            score -= len(board.pieces(piece_type, chess.BLACK)) * value

        if board.turn == chess.BLACK:
            score = -score
        return score

    def _ordered_moves(self, board: chess.Board, tt_move: Optional[chess.Move]) -> list[chess.Move]:
        return sorted(
            board.legal_moves,
            key=lambda move: (move == tt_move, self._move_order_score(board, move)),
            reverse=True,
        )

    @staticmethod
    def _move_order_score(board: chess.Board, move: chess.Move) -> int:
        score = 0
        if board.is_capture(move):
            victim = board.piece_at(move.to_square)
            if victim is None and board.is_en_passant(move):
                victim_value = PIECE_VALUES[chess.PAWN]
            else:
                victim_value = PIECE_VALUES[victim.piece_type] if victim else 0
            attacker = board.piece_at(move.from_square)
            attacker_value = PIECE_VALUES[attacker.piece_type] if attacker else 0
            score += 10_000 + 10 * victim_value - attacker_value
        if move.promotion:
            score += 8_000 + PIECE_VALUES[move.promotion]
        return score

    @staticmethod
    def _key(board: chess.Board) -> str:
        return board.fen(en_passant="fen")

    @staticmethod
    def _terminal_score(board: chess.Board, ply: int) -> int:
        if board.is_checkmate():
            return -MATE_SCORE + ply
        return 0
