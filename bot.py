#!/usr/bin/env python3
"""
Read a 3x3 tic-tac-toe board from stdin with pipe-delimited cells per row, place one best move,
and write the board back in the same format.

Input example:
X|O|.
.|X|O
O|.|X

Output example (after placing one move for the player to move):
X|O|.
.|X|O
O|X|X
"""
from functools import lru_cache
import sys

EMPTY = '.'
PLAYERS = ('X', 'O')

def parse_input(text):
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip() != '']
    if len(lines) != 3:
        raise ValueError("Expected exactly 3 non-empty rows.")
    board = []
    for ln in lines:
        parts = [p.strip().upper() for p in ln.split('|')]
        if len(parts) != 3:
            raise ValueError("Each row must contain exactly 3 pipe-delimited cells.")
        for ch in parts:
            if ch not in ('X', 'O', '.'):
                raise ValueError(f"Invalid cell '{ch}' (allowed: X, O, .).")
        board.append(parts)
    return board

def board_to_key(b):
    return ''.join(''.join(row) for row in b)

def winner(b):
    lines = []
    for i in range(3):
        lines.append(b[i][0] + b[i][1] + b[i][2])
        lines.append(b[0][i] + b[1][i] + b[2][i])
    lines.append(b[0][0] + b[1][1] + b[2][2])
    lines.append(b[0][2] + b[1][1] + b[2][0])
    if 'XXX' in lines:
        return 'X'
    if 'OOO' in lines:
        return 'O'
    return None

def count_pieces(b):
    flat = [c for row in b for c in row]
    return flat.count('X'), flat.count('O')

def is_full(b):
    return all(c != EMPTY for row in b for c in row)

def valid_position(b):
    x_count, o_count = count_pieces(b)
    if not (x_count == o_count or x_count == o_count + 1):
        return False, f"Invalid counts: X={x_count}, O={o_count}"
    # Check for both winners
    x_win = False
    o_win = False
    coords = []
    for i in range(3):
        coords.append([(i,0),(i,1),(i,2)])
        coords.append([(0,i),(1,i),(2,i)])
    coords.append([(0,0),(1,1),(2,2)])
    coords.append([(0,2),(1,1),(2,0)])
    for cset in coords:
        s = ''.join(b[r][c] for r,c in cset)
        if s == 'XXX':
            x_win = True
        if s == 'OOO':
            o_win = True
    if x_win and o_win:
        return False, "Both players have winning lines."
    # If X won, they must have one more move than O
    if x_win and x_count != o_count + 1:
        return False, "X has winning line but counts mismatch."
    # If O won, counts must be equal
    if o_win and x_count != o_count:
        return False, "O has winning line but counts mismatch."
    return True, "OK"

def legal_moves(b):
    return [(r,c) for r in range(3) for c in range(3) if b[r][c] == EMPTY]

def make_move(b, r, c, p):
    nb = [row.copy() for row in b]
    nb[r][c] = p
    return nb

def other(p):
    return 'O' if p == 'X' else 'X'

def evaluate_terminal(b):
    w = winner(b)
    if w == 'X':
        return 1
    if w == 'O':
        return -1
    if is_full(b):
        return 0
    return None

@lru_cache(maxsize=None)
def minimax_key(key, player):
    b = [list(key[i*3:(i+1)*3]) for i in range(3)]
    term = evaluate_terminal(b)
    if term is not None:
        return term
    moves = legal_moves(b)
    if player == 'X':
        best = -2
        for r,c in moves:
            val = minimax_key(board_to_key(make_move(b,r,c,'X')), 'O')
            if val > best:
                best = val
                if best == 1:
                    break
        return best
    else:
        best = 2
        for r,c in moves:
            val = minimax_key(board_to_key(make_move(b,r,c,'O')), 'X')
            if val < best:
                best = val
                if best == -1:
                    break
        return best

def choose_best_move(b, player):
    moves = legal_moves(b)
    if not moves:
        return None
    results = []
    for r,c in moves:
        nb = make_move(b,r,c,player)
        score = minimax_key(board_to_key(nb), other(player))
        results.append((r,c,score))
    # For X, higher score better; for O, lower score better
    if player == 'X':
        best_score = max(s for _,_,s in results)
    else:
        best_score = min(s for _,_,s in results)
    # deterministic tie-breaker: smallest row then col
    bests = sorted((r,c,s) for r,c,s in results if s == best_score)
    return bests[0]  # (r,c,score)

def format_board(b):
    return '\n'.join('|'.join(row) for row in b)

def main():
    text = sys.stdin.read()
    try:
        board = parse_input(text)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    valid, msg = valid_position(board)
    if not valid:
        print(format_board(board))
        print(f"# Invalid position: {msg}", file=sys.stderr)
        sys.exit(1)

    if winner(board) is not None or is_full(board):
        # Game already over: output unchanged board
        print(format_board(board))
        sys.exit(0)

    x_count, o_count = count_pieces(board)
    to_move = 'X' if x_count == o_count else 'O'

    minimax_key.cache_clear()
    chosen = choose_best_move(board, to_move)
    if chosen is None:
        print(format_board(board))
        sys.exit(0)
    r, c, _ = chosen
    board = make_move(board, r, c, to_move)
    print(format_board(board))

if __name__ == "__main__":
    main()