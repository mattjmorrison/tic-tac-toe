Program Input (STDIN)

```python
"1|2|3\n4|5|6\n7|8|9\n"
```

Program Output (STDOUT)

```python
"1|2|3\n4|5|6\n7|8|9\n"
```

Valid Values for the Numbers 1-9

`.` for an unused space
`X` for the `X` player
`O` for the `O` player

Your program must read that string from STDIN

for example:

```python
    import sys
    text = sys.stdin.read()
```

Your program must place either an `X` or an `O` depending on which player's turn it is. If you are first, and the board is empty, you are `X`, if you are 2nd and there is already an `X` on the board, you are `O`. If there are an equal number of `X`s and `O`s on the board and it is your turn, you are `X`s, if there are more `X`s than `O`s on the board and it is your turn, you're `O`s.

Your program must place a new `X` or `O` and not overlay one that has already been placed.

3 `X`s or 3 `O`s in a row vertically, horizonally, or diagonally will win the game.

Your program will be given the current state of the board, will write the new state of the board and then exit. Your program will not retain any state between turns.
