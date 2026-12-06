#!/usr/bin/env python3
"""
Connect Four
------------
The classic Connect Four game in your terminal. Drop discs into
columns and be the first to connect four in a row — horizontally,
vertically, or diagonally. Play against a friend or against the
built-in AI, which uses the minimax algorithm with alpha-beta
pruning to choose its moves.

Usage:
    python connect_four.py
"""

import sys

ROWS = 6
COLS = 7
EMPTY = "."
PLAYER = "X"
AI = "O"


class ConnectFour:
    def __init__(self) -> None:
        self.board = [[EMPTY] * COLS for _ in range(ROWS)]

    def display(self) -> None:
        print()
        for row in self.board:
            print("| " + " | ".join(row) + " |")
        print("  " + "   ".join(str(c + 1) for c in range(COLS)))

    def valid_columns(self) -> list[int]:
        return [c for c in range(COLS) if self.board[0][c] == EMPTY]

    def drop(self, col: int, piece: str) -> int | None:
        """Drop a piece into a column. Returns the row it landed on."""
        for r in range(ROWS - 1, -1, -1):
            if self.board[r][col] == EMPTY:
                self.board[r][col] = piece
                return r
        return None

    def undo(self, row: int, col: int) -> None:
        self.board[row][col] = EMPTY

    def is_full(self) -> bool:
        return not self.valid_columns()

    def check_win(self, piece: str) -> bool:
        b = self.board
        # Horizontal
        for r in range(ROWS):
            for c in range(COLS - 3):
                if all(b[r][c + i] == piece for i in range(4)):
                    return True
        # Vertical
        for r in range(ROWS - 3):
            for c in range(COLS):
                if all(b[r + i][c] == piece for i in range(4)):
                    return True
        # Diagonal down-right
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                if all(b[r + i][c + i] == piece for i in range(4)):
                    return True
        # Diagonal up-right
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                if all(b[r - i][c + i] == piece for i in range(4)):
                    return True
        return False

    def _score_window(self, window: list[str], piece: str) -> int:
        opponent = PLAYER if piece == AI else AI
        score = 0
        if window.count(piece) == 4:
            score += 100
        elif window.count(piece) == 3 and window.count(EMPTY) == 1:
            score += 5
        elif window.count(piece) == 2 and window.count(EMPTY) == 2:
            score += 2
        if window.count(opponent) == 3 and window.count(EMPTY) == 1:
            score -= 4
        return score

    def evaluate(self, piece: str) -> int:
        score = 0
        b = self.board
        center = [b[r][COLS // 2] for r in range(ROWS)]
        score += center.count(piece) * 3
        for r in range(ROWS):
            for c in range(COLS - 3):
                score += self._score_window([b[r][c + i] for i in range(4)], piece)
        for r in range(ROWS - 3):
            for c in range(COLS):
                score += self._score_window([b[r + i][c] for i in range(4)], piece)
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                score += self._score_window([b[r + i][c + i] for i in range(4)], piece)
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                score += self._score_window([b[r - i][c + i] for i in range(4)], piece)
        return score

    def minimax(self, depth: int, alpha: float, beta: float,
                maximizing: bool) -> tuple[int | None, float]:
        valid = self.valid_columns()
        if self.check_win(AI):
            return None, 1_000_000
        if self.check_win(PLAYER):
            return None, -1_000_000
        if depth == 0 or not valid:
            return None, self.evaluate(AI)

        if maximizing:
            best_col, best_score = valid[0], float("-inf")
            for col in valid:
                row = self.drop(col, AI)
                _, score = self.minimax(depth - 1, alpha, beta, False)
                self.undo(row, col)
                if score > best_score:
                    best_col, best_score = col, score
                alpha = max(alpha, best_score)
                if alpha >= beta:
                    break
            return best_col, best_score
        else:
            best_col, best_score = valid[0], float("inf")
            for col in valid:
                row = self.drop(col, PLAYER)
                _, score = self.minimax(depth - 1, alpha, beta, True)
                self.undo(row, col)
                if score < best_score:
                    best_col, best_score = col, score
                beta = min(beta, best_score)
                if alpha >= beta:
                    break
            return best_col, best_score

    def ai_move(self, depth: int = 4) -> int:
        col, _ = self.minimax(depth, float("-inf"), float("inf"), True)
        return col if col is not None else self.valid_columns()[0]


def ask_column(game: ConnectFour, player_name: str) -> int | None:
    while True:
        try:
            raw = input(f"{player_name}, choose a column (1-{COLS}): ").strip()
        except EOFError:
            return None
        if raw.isdigit():
            col = int(raw) - 1
            if col in game.valid_columns():
                return col
        print("Invalid column. Try again.")


def play(vs_ai: bool) -> None:
    game = ConnectFour()
    turn = PLAYER
    names = {PLAYER: "Player 1 (X)", AI: "Player 2 (O)"}
    if vs_ai:
        names[AI] = "AI (O)"

    game.display()
    while True:
        if vs_ai and turn == AI:
            col = game.ai_move()
            print(f"AI chooses column {col + 1}")
        else:
            col = ask_column(game, names[turn])
            if col is None:
                print("\nGame ended.")
                return
        game.drop(col, turn)
        game.display()

        if game.check_win(turn):
            print(f"\n{names[turn]} wins! Congratulations!")
            return
        if game.is_full():
            print("\nIt's a draw!")
            return
        turn = AI if turn == PLAYER else PLAYER


def main() -> None:
    print("Welcome to Connect Four!")
    print("1. Play against the AI")
    print("2. Two players")
    try:
        choice = input("Choose a mode (1/2): ").strip()
    except EOFError:
        print()
        return
    play(vs_ai=(choice != "2"))


if __name__ == "__main__":
    main()
