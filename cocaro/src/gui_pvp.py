import tkinter as tk
from tkinter import messagebox
from logic_pvp import is_win
import subprocess
import sys
import os

WINDOW_SIZE = 600
EMPTY = '.'
PLAYER_X = 'X'
PLAYER_O = 'O'


class CaroPvPGame:

    def __init__(self, root, board_size):
        self.root = root
        self.BOARD_SIZE = board_size
        self.CELL_SIZE = WINDOW_SIZE // board_size
        self.board = [[EMPTY] * board_size for _ in range(board_size)]
        self.current_player = PLAYER_X
        self.move_history = []
        self.last_move = None
        self.game_over = False

        self.root.title("Cờ Caro - Người vs Người (Nhấn ESC để thoát)")
        self.main_frame = tk.Frame(root)
        self.main_frame.pack()

        self.canvas = tk.Canvas(self.main_frame, width=WINDOW_SIZE, height=WINDOW_SIZE, bg='white')
        self.canvas.pack(side=tk.LEFT)
        self.canvas.bind("<Button-1>", self.player_move)

        self.control_frame = tk.Frame(self.main_frame)
        self.control_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)

        tk.Label(self.control_frame, text="Kích thước:", font=("Arial", 16, "bold")).pack(pady=10)

        for size in [3, 11, 15]:
            tk.Button(self.control_frame, text=f"{size}x{size}", font=("Arial", 12, "bold"), width=10, height=2,
                      command=lambda s=size: self.resize_board(s)).pack(pady=5)

        tk.Button(self.control_frame, text="Hoàn tác", font=("Arial", 12, "bold"), width=10, height=2,
                  command=self.undo_move).pack(pady=20)

        tk.Button(self.control_frame, text="Chơi lại", font=("Arial", 12, "bold"), width=10, height=2,
                  command=self.reset_game).pack(pady=5)

        self.root.bind("<Escape>", self.back_to_menu)

        self.draw_board()
        self.update_board()

    def back_to_menu(self, event=None):
        self.root.destroy()
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            menu_script_path = os.path.join(current_dir,  "main_menu.py")


            if os.path.exists(menu_script_path):
                subprocess.Popen([sys.executable, menu_script_path],
                                 creationflags=subprocess.DETACHED_PROCESS)
            else:
                messagebox.showerror("Lỗi", f"Không tìm thấy file menu:\n{menu_script_path}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể mở lại menu: {e}")

    def draw_board(self):
        self.canvas.delete("all")
        for i in range(1, self.BOARD_SIZE):
            self.canvas.create_line(i * self.CELL_SIZE, 0, i * self.CELL_SIZE, WINDOW_SIZE)
            self.canvas.create_line(0, i * self.CELL_SIZE, WINDOW_SIZE, i * self.CELL_SIZE)

    def find_winning_positions(self, player, last_move):
        if self.BOARD_SIZE < 5 or not last_move:
            return []

        x, y = last_move
        directions = [(1, 0), (0, 1), (1, 1), (1, -1)]

        for dx, dy in directions:
            line = [(x, y)]
            for i in range(1, 5):
                nx, ny = x + i * dx, y + i * dy
                if 0 <= nx < self.BOARD_SIZE and 0 <= ny < self.BOARD_SIZE and self.board[nx][ny] == player:
                    line.append((nx, ny))
                else:
                    break
            for i in range(1, 5):
                nx, ny = x - i * dx, y - i * dy
                if 0 <= nx < self.BOARD_SIZE and 0 <= ny < self.BOARD_SIZE and self.board[nx][ny] == player:
                    line.append((nx, ny))
                else:
                    break

            if len(line) >= 5:
                return line
        return []

    def update_board(self):
        self.canvas.delete("piece", "highlight")

        winning_line = []
        if self.game_over:
            winner = PLAYER_O if self.current_player == PLAYER_X else PLAYER_X
            winning_line = self.find_winning_positions(winner, self.last_move)

        for i in range(self.BOARD_SIZE):
            for j in range(self.BOARD_SIZE):
                if self.board[i][j] != EMPTY:
                    color = "blue" if self.board[i][j] == PLAYER_X else "red"
                    if (i, j) in winning_line:
                        color = "darkgreen" if self.board[i][j] == PLAYER_X else "darkred"
                    self.draw_piece(i, j, color)

        if self.last_move:
            i, j = self.last_move
            highlight_color = "yellow" if self.board[i][j] == PLAYER_X else "orange"
            self.canvas.create_rectangle(j * self.CELL_SIZE + 2, i * self.CELL_SIZE + 2,
                                         (j + 1) * self.CELL_SIZE - 2, (i + 1) * self.CELL_SIZE - 2,
                                         outline=highlight_color, width=3, tags="highlight")

    def draw_piece(self, x, y, color):
        cx = y * self.CELL_SIZE + self.CELL_SIZE // 2
        cy = x * self.CELL_SIZE + self.CELL_SIZE // 2
        piece = self.board[x][y]
        self.canvas.create_text(cx, cy, text=piece, font=("Arial", self.CELL_SIZE // 2, "bold"), fill=color,
                                tags="piece")

    def player_move(self, event):
        if self.game_over:
            return

        x = event.y // self.CELL_SIZE
        y = event.x // self.CELL_SIZE
        if 0 <= x < self.BOARD_SIZE and 0 <= y < self.BOARD_SIZE and self.board[x][y] == EMPTY:
            self.board[x][y] = self.current_player
            self.move_history.append((x, y, self.current_player))
            self.last_move = (x, y)

            if is_win(self.board, self.current_player, self.BOARD_SIZE):
                self.game_over = True
                self.update_board()
                self.show_custom_message(f"Người chơi {self.current_player} thắng!")
                return

            if all(cell != EMPTY for row in self.board for cell in row):
                self.game_over = True
                self.update_board()
                self.show_custom_message("Hòa! Không còn nước đi!")
                return

            self.current_player = PLAYER_O if self.current_player == PLAYER_X else PLAYER_X
            self.update_board()

    def undo_move(self):
        if self.game_over:
            self.game_over = False

        if len(self.move_history) >= 1:
            x, y, player = self.move_history.pop()
            self.board[x][y] = EMPTY
            self.current_player = player
            self.last_move = self.move_history[-1][:2] if self.move_history else None
            self.update_board()

    def reset_game(self):
        self.board = [[EMPTY] * self.BOARD_SIZE for _ in range(self.BOARD_SIZE)]
        self.move_history.clear()
        self.current_player = PLAYER_X
        self.last_move = None
        self.game_over = False
        self.draw_board()
        self.update_board()

    def resize_board(self, new_size):
        self.BOARD_SIZE = new_size
        self.CELL_SIZE = WINDOW_SIZE // new_size
        self.reset_game()

    def show_custom_message(self, text):
        msg_win = tk.Toplevel(self.root)
        msg_win.title("Kết thúc")
        msg_win.geometry("400x200")
        msg_win.resizable(False, False)
        msg_win.transient(self.root)
        msg_win.grab_set()

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 200) // 2
        msg_win.geometry(f"400x200+{x}+{y}")

        label = tk.Label(msg_win, text=text, font=("Arial", 18, "bold"))
        label.pack(pady=30)

        btn = tk.Button(msg_win, text="OK", font=("Arial", 16, "bold"), width=10, command=msg_win.destroy)
        btn.pack(pady=10)

        msg_win.protocol("WM_DELETE_WINDOW", msg_win.destroy)


def center_window(root, width, height):
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    root.geometry(f'{width}x{height}+{x}+{y}')


if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    app = CaroPvPGame(root, board_size=15)
    center_window(root, WINDOW_SIZE + 150, WINDOW_SIZE + 40)
    root.mainloop()
