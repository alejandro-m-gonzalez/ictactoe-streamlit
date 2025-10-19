from typing import List, Optional, Tuple

# ---------- Core representation ----------
# Board is a list of 9 cells (0..8). Each cell is "X", "O", or " " (empty).
Board = List[str]
EMPTY = " "
X = "X"
O = "O"

WIN_TRIPLES = [
    (0,1,2), (3,4,5), (6,7,8),  # rows
    (0,3,6), (1,4,7), (2,5,8),  # cols
    (0,4,8), (2,4,6)            # diags
]

def new_board() -> Board:
    return [EMPTY]*9

def current_player(board: Board) -> str:
    # X always starts; player with fewer marks moves next.
    x_count = board.count(X)
    o_count = board.count(O)
    return X if x_count == o_count else O

def is_legal(board: Board, pos: int) -> bool:
    return 0 <= pos < 9 and board[pos] == EMPTY and winner(board) is None

def play(board: Board, pos: int, symbol: str) -> Board:
    # Returns a NEW board with the move applied. Assumes legal.
    nb = board[:]
    nb[pos] = symbol
    return nb

def available_moves(board: Board):
    return [i for i, v in enumerate(board) if v == EMPTY]

def winner(board: Board) -> Optional[str]:
    for a,b,c in WIN_TRIPLES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    return None

def winning_line(board: Board) -> Optional[Tuple[int,int,int]]:
    for a,b,c in WIN_TRIPLES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return (a,b,c)
    return None

def is_draw(board: Board) -> bool:
    return winner(board) is None and EMPTY not in board

def pretty_cell(v: str) -> str:
    if v == X: return "❌"
    if v == O: return "⭕"
    return "⬜"  # empty
