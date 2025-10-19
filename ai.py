from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple, Optional, Dict, Any, Callable
import time

from game import Board, X, O, EMPTY, available_moves, play, winner, is_draw

@dataclass
class SearchStats:
    nodes: int = 0
    pruned: int = 0
    elapsed_ms: float = 0.0
    algo: str = "Alpha-Beta"

    @property
    def pruning_efficiency(self) -> float:
        return (self.pruned / self.nodes * 100.0) if self.nodes > 0 else 0.0

# ---------- Public API ----------

def best_move(board: Board, ai_symbol: str, algo: str = "Alpha-Beta") -> Tuple[int, int, SearchStats]:
    """
    Return (pos, score, stats) for the optimal move for ai_symbol.
    score uses classic assignment convention: +10 AI win, -10 AI loss, 0 draw.
    algo in {"Minimax", "Alpha-Beta"}.
    """
    algo = algo.strip()
    if algo not in {"Minimax", "Alpha-Beta"}:
        algo = "Alpha-Beta"

    start = time.perf_counter()
    if algo == "Minimax":
        pos, score, stats = _best_move_minimax(board, ai_symbol)
        stats.algo = "Minimax"
    else:
        pos, score, stats = _best_move_alphabeta(board, ai_symbol)
        stats.algo = "Alpha-Beta"
    stats.elapsed_ms = (time.perf_counter() - start) * 1000.0
    return pos, score, stats

# ---------- Scoring helpers ----------

def _terminal_score(board: Board, ai: str, opp: str, depth: int) -> Optional[int]:
    w = winner(board)
    if w == ai:
        return 10 - depth  # prefer faster wins
    if w == opp:
        return depth - 10  # prefer slower losses
    if is_draw(board):
        return 0
    return None

# ---------- Minimax (no pruning) ----------

def _best_move_minimax(board: Board, ai: str) -> Tuple[int, int, SearchStats]:
    opp = O if ai == X else X
    stats = SearchStats(algo="Minimax")
    best_pos = -1
    best_score = -999

    for pos in available_moves(board):
        score = _minimax_min(play(board, pos, ai), ai, opp, 1, stats)
        if score > best_score:
            best_score = score
            best_pos = pos
    return best_pos, best_score, stats

def _minimax_max(board: Board, ai: str, opp: str, depth: int, stats: SearchStats) -> int:
    stats.nodes += 1
    ts = _terminal_score(board, ai, opp, depth)
    if ts is not None:
        return ts
    value = -999
    for pos in available_moves(board):
        value = max(value, _minimax_min(play(board, pos, ai), ai, opp, depth + 1, stats))
    return value

def _minimax_min(board: Board, ai: str, opp: str, depth: int, stats: SearchStats) -> int:
    stats.nodes += 1
    ts = _terminal_score(board, ai, opp, depth)
    if ts is not None:
        return ts
    value = 999
    for pos in available_moves(board):
        value = min(value, _minimax_max(play(board, pos, opp), ai, opp, depth + 1, stats))
    return value

# ---------- Alpha-Beta ----------

def _best_move_alphabeta(board: Board, ai: str) -> Tuple[int, int, SearchStats]:
    opp = O if ai == X else X
    stats = SearchStats(algo="Alpha-Beta")
    best_pos = -1
    best_score = -999

    alpha, beta = -999, 999
    for pos in available_moves(board):
        score = _ab_min(play(board, pos, ai), ai, opp, 1, alpha, beta, stats)
        if score > best_score:
            best_score = score
            best_pos = pos
        alpha = max(alpha, best_score)
    return best_pos, best_score, stats

def _ab_max(board: Board, ai: str, opp: str, depth: int, alpha: int, beta: int, stats: SearchStats) -> int:
    stats.nodes += 1
    ts = _terminal_score(board, ai, opp, depth)
    if ts is not None:
        return ts
    value = -999
    for pos in available_moves(board):
        value = max(value, _ab_min(play(board, pos, ai), ai, opp, depth + 1, alpha, beta, stats))
        alpha = max(alpha, value)
        if alpha >= beta:
            stats.pruned += 1
            break
    return value

def _ab_min(board: Board, ai: str, opp: str, depth: int, alpha: int, beta: int, stats: SearchStats) -> int:
    stats.nodes += 1
    ts = _terminal_score(board, ai, opp, depth)
    if ts is not None:
        return ts
    value = 999
    for pos in available_moves(board):
        value = min(value, _ab_max(play(board, pos, opp), ai, opp, depth + 1, alpha, beta, stats))
        beta = min(beta, value)
        if alpha >= beta:
            stats.pruned += 1
            break
    return value
