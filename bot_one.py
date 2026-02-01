import sys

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

def make_move(b, r, c, p):
    nb = [row.copy() for row in b]
    nb[r][c] = p
    return nb

def count_pieces(b):
    flat = [c for row in b for c in row]
    return flat.count('X'), flat.count('O')


def format_board(b):
    return '\n'.join('|'.join(row) for row in b)


def main():
    text = sys.stdin.read()
    try:
        board = parse_input(text)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    x_count, o_count = count_pieces(board)
    to_move = 'X' if x_count == o_count else 'O'

    r, c, _ = (0, 0, None)
    board = make_move(board, r, c, to_move)
    print(format_board(board))


if __name__ == "__main__":
    main()