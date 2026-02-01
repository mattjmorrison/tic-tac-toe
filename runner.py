#!/usr/bin/env python3
"""
Call two tic-tac-toe "placer" scripts alternately, starting from a blank board.
Each script is invoked with the current board on stdin (pipe-delimited rows).
The stdout of one script is passed as stdin to the next, and so on, until a win
or draw is reached or an error is detected.

Usage:
    python call_tictactoe.py script1.py script2.py

script1 goes first (plays X), script2 goes second (plays O).
"""
import argparse
import subprocess
import sys
import textwrap

EMPTY = '.'

blank_board = textwrap.dedent("""\
.|.|.
.|.|.
.|.|.
""")

def parse_board(text):
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip() != '']
    if len(lines) != 3:
        raise ValueError(f"Expected 3 non-empty rows, got {len(lines)}")
    board = []
    for ln in lines:
        parts = [p.strip().upper() for p in ln.split('|')]
        if len(parts) != 3:
            raise ValueError(f"Each row must have 3 pipe-delimited cells: '{ln}'")
        for ch in parts:
            if ch not in ('X', 'O', EMPTY):
                raise ValueError(f"Invalid cell '{ch}' (allowed: X, O, .)")
        board.append(parts)
    return board

def format_board(board):
    return '\n'.join('|'.join(row) for row in board)

def count_pieces(board):
    flat = [c for row in board for c in row]
    return flat.count('X'), flat.count('O'), flat.count(EMPTY)

def winner(board):
    lines = []
    for i in range(3):
        lines.append(board[i][0] + board[i][1] + board[i][2])  # row
        lines.append(board[0][i] + board[1][i] + board[2][i])  # col
    lines.append(board[0][0] + board[1][1] + board[2][2])
    lines.append(board[0][2] + board[1][1] + board[2][0])
    if 'XXX' in lines:
        return 'X'
    if 'OOO' in lines:
        return 'O'
    return None

def run_script(script, input_text, timeout=None):
    proc = subprocess.run([sys.executable, script],
                          input=input_text,
                          text=True,
                          capture_output=True,
                          timeout=timeout)
    return proc

def main():
    ap = argparse.ArgumentParser(description="Alternate two tic-tac-toe scripts until game over.")
    ap.add_argument('script1', help="First script (goes first, plays X)")
    ap.add_argument('script2', help="Second script (goes second, plays O)")
    ap.add_argument('--timeout', type=float, default=5.0, help="per-call timeout seconds (default 5s)")
    ap.add_argument('--max-moves', type=int, default=9, help="max moves to allow (default 9)")
    ap.add_argument('--verbose', '-v', action='store_true')
    args = ap.parse_args()

    current_text = blank_board
    try:
        current_board = parse_board(current_text)
    except ValueError as e:
        print("Internal error parsing blank board:", e, file=sys.stderr)
        sys.exit(1)

    scripts = [args.script1, args.script2]
    player_names = ['X', 'O']  # script0 plays X, script1 plays O
    turn = 0  # index into scripts: 0 -> script1 (X), 1 -> script2 (O)

    print("Starting board:")
    print(current_text, end="\n\n")

    prev_board = current_board
    prev_x, prev_o, prev_empty = count_pieces(prev_board)

    for move_num in range(1, args.max_moves + 1):
        script = scripts[turn]
        if args.verbose:
            print(f"Move {move_num}: invoking {script} (player {player_names[turn]})")

        try:
            proc = run_script(script, current_text, timeout=args.timeout)
        except subprocess.TimeoutExpired:
            print(f"Script {script} timed out.", file=sys.stderr)
            sys.exit(1)

        if proc.returncode != 0:
            print(f"Script {script} exited with code {proc.returncode}.", file=sys.stderr)
            if proc.stdout:
                print("Stdout:")
                print(proc.stdout)
            if proc.stderr:
                print("Stderr:", file=sys.stderr)
                print(proc.stderr, file=sys.stderr)
            sys.exit(1)

        new_text = proc.stdout
        # normalize: ensure there are exactly 3 rows and pipe-delimited cells
        try:
            new_board = parse_board(new_text)
        except ValueError as e:
            print(f"Script {script} produced invalid board output: {e}", file=sys.stderr)
            print("Raw stdout:")
            print(new_text)
            sys.exit(1)

        # Validate that exactly one new piece was placed
        x_count, o_count, empty_count = count_pieces(new_board)
        dx = x_count - prev_x
        do = o_count - prev_o
        total_new = (x_count + o_count) - (prev_x + prev_o)
        if total_new != 1:
            print(f"Script {script} must place exactly one move; piece count changed by {total_new}.", file=sys.stderr)
            print("Previous board:")
            print(format_board(prev_board))
            print("New board:")
            print(format_board(new_board))
            sys.exit(1)
        # check that the player who moved matches expectation
        expected_player = player_names[turn]
        moved_symbol = None
        if dx == 1 and do == 0:
            moved_symbol = 'X'
        elif do == 1 and dx == 0:
            moved_symbol = 'O'
        else:
            print("Unexpected piece count changes (dx,do) =", (dx,do), file=sys.stderr)
            print("Previous board:")
            print(format_board(prev_board))
            print("New board:")
            print(format_board(new_board))
            sys.exit(1)
        if moved_symbol != expected_player:
            print(f"Unexpected player moved: expected {expected_player}, but {moved_symbol} was placed.", file=sys.stderr)
            print("Previous board:")
            print(format_board(prev_board))
            print("New board:")
            print(format_board(new_board))
            sys.exit(1)

        # print the board after this move
        print(f"After move {move_num} by {script} ({moved_symbol}):")
        print(format_board(new_board), end="\n\n")

        # check for winner or draw
        w = winner(new_board)
        if w is not None:
            print(f"Winner: {w}")
            sys.exit(0)
        if empty_count == 0:
            print("Game is a draw.")
            sys.exit(0)

        # prepare for next iteration
        current_text = format_board(new_board)
        prev_board = new_board
        prev_x, prev_o, prev_empty = x_count, o_count, empty_count
        turn ^= 1  # switch scripts

    print("Reached maximum number of moves without a terminal result.", file=sys.stderr)
    sys.exit(1)

if __name__ == "__main__":
    main()