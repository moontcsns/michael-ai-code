import tkinter as tk
from tkinter import messagebox


PLAYER = "X"
AI = "O"
EMPTY = ""


class TicTacToeAI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tic Tac Toe vs AI")
        self.root.resizable(False, False)

        self.board = [EMPTY] * 9
        self.game_over = False

        self.status = tk.Label(
            root,
            text="Your turn (X)",
            font=("Arial", 16, "bold"),
            padx=12,
            pady=12,
        )
        self.status.grid(row=0, column=0, columnspan=3, sticky="ew")

        self.buttons = []
        for index in range(9):
            button = tk.Button(
                root,
                text="",
                font=("Arial", 34, "bold"),
                width=4,
                height=2,
                command=lambda square=index: self.player_move(square),
            )
            button.grid(row=(index // 3) + 1, column=index % 3, padx=4, pady=4)
            self.buttons.append(button)

        self.restart_button = tk.Button(
            root,
            text="Restart",
            font=("Arial", 13, "bold"),
            command=self.restart,
        )
        self.restart_button.grid(row=4, column=0, columnspan=3, sticky="ew", padx=4, pady=(8, 4))

    def player_move(self, square):
        if self.game_over or self.board[square] != EMPTY:
            return

        self.set_square(square, PLAYER)
        if self.finish_turn():
            return

        self.status.config(text="AI thinking...")
        self.root.after(250, self.ai_move)

    def ai_move(self):
        if self.game_over:
            return

        best_square = self.find_best_move()
        if best_square is not None:
            self.set_square(best_square, AI)

        if not self.finish_turn():
            self.status.config(text="Your turn (X)")

    def set_square(self, square, mark):
        self.board[square] = mark
        color = "#1d4ed8" if mark == PLAYER else "#b91c1c"
        self.buttons[square].config(text=mark, disabledforeground=color, state=tk.DISABLED)

    def finish_turn(self):
        winner = self.get_winner(self.board)
        if winner:
            self.game_over = True
            message = "You win!" if winner == PLAYER else "AI wins!"
            self.status.config(text=message)
            messagebox.showinfo("Game over", message)
            return True

        if EMPTY not in self.board:
            self.game_over = True
            self.status.config(text="Draw!")
            messagebox.showinfo("Game over", "It's a draw!")
            return True

        return False

    def find_best_move(self):
        best_score = -10
        best_square = None

        for square in self.open_squares(self.board):
            self.board[square] = AI
            score = self.minimax(self.board, is_ai_turn=False)
            self.board[square] = EMPTY

            if score > best_score:
                best_score = score
                best_square = square

        return best_square

    def minimax(self, board, is_ai_turn):
        winner = self.get_winner(board)
        if winner == AI:
            return 1
        if winner == PLAYER:
            return -1
        if EMPTY not in board:
            return 0

        if is_ai_turn:
            best_score = -10
            for square in self.open_squares(board):
                board[square] = AI
                best_score = max(best_score, self.minimax(board, is_ai_turn=False))
                board[square] = EMPTY
            return best_score

        best_score = 10
        for square in self.open_squares(board):
            board[square] = PLAYER
            best_score = min(best_score, self.minimax(board, is_ai_turn=True))
            board[square] = EMPTY
        return best_score

    def open_squares(self, board):
        return [index for index, mark in enumerate(board) if mark == EMPTY]

    def get_winner(self, board):
        winning_lines = (
            (0, 1, 2),
            (3, 4, 5),
            (6, 7, 8),
            (0, 3, 6),
            (1, 4, 7),
            (2, 5, 8),
            (0, 4, 8),
            (2, 4, 6),
        )

        for first, second, third in winning_lines:
            if board[first] and board[first] == board[second] == board[third]:
                return board[first]
        return None

    def restart(self):
        self.board = [EMPTY] * 9
        self.game_over = False
        self.status.config(text="Your turn (X)")
        for button in self.buttons:
            button.config(text="", state=tk.NORMAL)


if __name__ == "__main__":
    root = tk.Tk()
    TicTacToeAI(root)
    root.mainloop()
