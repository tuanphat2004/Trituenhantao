import tkinter as tk
from tkinter import messagebox
import sys
import subprocess
import threading
import queue
import os

from logic_caro import get_win_condition, check_win_at, get_winning_line, minimax, HUMAN, AI, EMPTY, transposition_table

WINDOW_SIZE = 600


class CaroGame:
    def __init__(self, root, board_size):
        self.root = root
        self.BOARD_SIZE = board_size
        self.CELL_SIZE = WINDOW_SIZE // board_size

        self.board = [[EMPTY] * board_size for _ in range(board_size)]
        self.move_history = []
        self.last_move = None
        self.game_ended = False
        self.winning_line = []

        self.ai_thinking = False
        self.ai_move_queue = queue.Queue()

        self.setup_ui()
        self.draw_board()

    def setup_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.title("Cờ Caro Người vs AI (Nhấn ESC để thoát)")
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack()

        self.canvas = tk.Canvas(self.main_frame, width=WINDOW_SIZE, height=WINDOW_SIZE, bg='white')
        self.canvas.pack(side=tk.LEFT)
        self.canvas.bind("<Button-1>", self.human_move)

        self.control_frame = tk.Frame(self.main_frame)
        self.control_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)

        tk.Label(self.control_frame, text=" Kích thước:", font=("Arial", 16)).pack(pady=10)
        for size in [3, 11, 15]:
            tk.Button(self.control_frame, text=f"{size}x{size}", font=("Arial", 16),
                      command=lambda s=size: self.resize_board(s)).pack(pady=5)

        tk.Button(self.control_frame, text="Hoàn tác", font=("Arial", 16), command=self.undo_move).pack(pady=20)
        tk.Button(self.control_frame, text="Reset", font=("Arial", 16), command=self.reset_game).pack(pady=5)

        # <<< THAY ĐỔI 1: GÁN SỰ KIỆN PHÍM ESCAPE CHO CỬA SỔ >>>
        self.root.bind("<Escape>", self.back_to_menu)

    def center_window(self, width, height):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def is_draw(self):
        return all(cell != EMPTY for row in self.board for cell in row)

    def draw_board(self):
        self.canvas.delete("all")
        for i in range(1, self.BOARD_SIZE):
            self.canvas.create_line(i * self.CELL_SIZE, 0, i * self.CELL_SIZE, WINDOW_SIZE)
            self.canvas.create_line(0, i * self.CELL_SIZE, WINDOW_SIZE, i * self.CELL_SIZE)
        self.update_pieces()

    def update_pieces(self):
        self.canvas.delete("piece", "highlight")
        winning_coords = set(self.winning_line)

        for r in range(self.BOARD_SIZE):
            for c in range(self.BOARD_SIZE):
                piece = self.board[r][c]
                if piece == EMPTY: continue
                color = "blue" if piece == HUMAN else "red"
                if self.game_ended and (r, c) in winning_coords:
                    color = "darkgreen" if piece == HUMAN else "darkred"
                self.draw_piece(r, c, color)
                if self.last_move == (r, c):
                    highlight_color = "yellow" if piece == HUMAN else "orange"
                    self.draw_highlight_border(r, c, highlight_color)

    def draw_piece(self, r, c, color):
        x = c * self.CELL_SIZE + self.CELL_SIZE // 2
        y = r * self.CELL_SIZE + self.CELL_SIZE // 2
        piece_char = 'X' if self.board[r][c] == HUMAN else 'O'
        self.canvas.create_text(x, y, text=piece_char, font=("Arial", self.CELL_SIZE // 2, "bold"), fill=color,
                                tags="piece")

    def draw_highlight_border(self, r, c, highlight_color):
        x0, y0 = c * self.CELL_SIZE + 2, r * self.CELL_SIZE + 2
        x1, y1 = (c + 1) * self.CELL_SIZE - 2, (r + 1) * self.CELL_SIZE - 2
        self.canvas.create_rectangle(x0, y0, x1, y1, outline=highlight_color, width=3, tags="highlight")

    def human_move(self, event):
        if self.ai_thinking or self.game_ended: return
        r, c = event.y // self.CELL_SIZE, event.x // self.CELL_SIZE
        if 0 <= r < self.BOARD_SIZE and 0 <= c < self.BOARD_SIZE and self.board[r][c] == EMPTY:
            self.board[r][c] = HUMAN
            self.move_history.append((r, c, HUMAN))
            self.last_move = (r, c)
            self.update_pieces()

            if check_win_at(self.board, HUMAN, r, c, self.BOARD_SIZE):
                self.game_ended = True
                self.winning_line = get_winning_line(self.board, HUMAN, r, c, self.BOARD_SIZE)
                self.update_pieces()
                self.ask_play_again("Bạn")
                return

            if self.is_draw():
                self.game_ended = True
                self.ask_play_again("Không ai")
                return

            self.start_ai_thread()

    def start_ai_thread(self):
        self.ai_thinking = True
        ai_thread = threading.Thread(target=self.run_ai_calculation, daemon=True)
        ai_thread.start()
        self.check_ai_result()

    #dosau
    def run_ai_calculation(self):
        if self.BOARD_SIZE == 3:
            total_pieces = self.BOARD_SIZE * self.BOARD_SIZE - sum(row.count(EMPTY) for row in self.board)
            if total_pieces == 1:
                if self.board[1][1] == HUMAN:
                    self.ai_move_queue.put((0, 0))
                    return
                else:
                    self.ai_move_queue.put((1, 1))
                    return

        total_pieces = self.BOARD_SIZE * self.BOARD_SIZE - sum(row.count(EMPTY) for row in self.board)
        if self.BOARD_SIZE < 15:
            max_depth = 4
        else:
            max_depth = 3 if total_pieces < 12 else 4
        print(f"Total pieces: {total_pieces}, AI is thinking with depth: {max_depth}")
        move, _ = minimax(self.board, self.BOARD_SIZE, max_depth, -sys.maxsize, sys.maxsize, True)
        self.ai_move_queue.put(move)

    def check_ai_result(self):
        try:
            move = self.ai_move_queue.get(block=False)
            if move:
                r, c = move
                if 0 <= r < self.BOARD_SIZE and 0 <= c < self.BOARD_SIZE and self.board[r][c] == EMPTY:
                    self.board[r][c] = AI
                    self.move_history.append((r, c, AI))
                    self.last_move = (r, c)
                    self.update_pieces()
                    if check_win_at(self.board, AI, r, c, self.BOARD_SIZE):
                        self.game_ended = True
                        self.winning_line = get_winning_line(self.board, AI, r, c, self.BOARD_SIZE)
                        self.update_pieces()
                        self.ask_play_again("AI")
                    elif self.is_draw():
                        self.game_ended = True
                        self.ask_play_again("Không ai")
            self.ai_thinking = False
        except queue.Empty:
            if not self.game_ended:
                self.root.after(100, self.check_ai_result)

    def undo_move(self):
        if self.ai_thinking:
            messagebox.showinfo("Thông báo", "Vui lòng chờ AI đi xong!")
            return
        if len(self.move_history) < 1:
            messagebox.showinfo("Thông báo", "Không có nước nào để hoàn tác!")
            return
        num_to_undo = 2 if len(self.move_history) >= 2 else 1
        for _ in range(num_to_undo):
            if not self.move_history: break
            r, c, _ = self.move_history.pop()
            self.board[r][c] = EMPTY

        self.game_ended = False
        self.winning_line = []
        self.last_move = self.move_history[-1][:2] if self.move_history else None
        transposition_table.clear()
        self.update_pieces()

    def ask_play_again(self, winner):
        dialog = tk.Toplevel(self.root)
        dialog.title("Kết thúc")
        dialog.geometry("350x200")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        board_center_x = self.root.winfo_x() + self.root.winfo_width() // 2
        board_center_y = self.root.winfo_y() + self.root.winfo_height() // 2
        dialog.geometry(f"350x200+{board_center_x - 175}+{board_center_y - 100}")

        tk.Label(dialog, text=f"{winner} thắng!", font=("Arial", 20, "bold")).pack(pady=15)
        tk.Label(dialog, text="Bạn có muốn chơi lại không?", font=("Arial", 16)).pack(pady=5)
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)

        def play_again():
            dialog.destroy()
            self.reset_game()

        def close_dialog():
            dialog.destroy()

        def exit_to_menu():
            dialog.destroy()
            self.back_to_menu()

        # Các nút to hơn
        tk.Button(button_frame, text="Chơi lại", command=play_again, width=12, height=2, font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Xem lại", command=close_dialog, width=12, height=2, font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Thoát", command=exit_to_menu, width=12, height=2, font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        dialog.protocol("WM_DELETE_WINDOW", close_dialog)


    def reset_game(self):
        self.board = [[EMPTY] * self.BOARD_SIZE for _ in range(self.BOARD_SIZE)]
        self.move_history.clear()
        self.last_move = None
        self.ai_thinking = False
        self.game_ended = False
        self.winning_line = []
        transposition_table.clear()
        self.draw_board()

    def resize_board(self, new_size):
        self.BOARD_SIZE = new_size
        self.CELL_SIZE = WINDOW_SIZE // new_size
        self.reset_game()


    def back_to_menu(self, event=None):
        
     
        self.root.destroy()
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            menu_script_path = os.path.join(current_dir,  "main_menu.py")

            
            if os.path.exists(menu_script_path):
                # Sử dụng lại cờ DETACHED_PROCESS cho Windows
                subprocess.Popen([sys.executable, menu_script_path], 
                                 creationflags=subprocess.DETACHED_PROCESS)
            else:
                messagebox.showerror("Lỗi", f"Không tìm thấy file menu:\n{menu_script_path}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể mở lại menu: {e}")
if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    try:
        start_size = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    except (ValueError, IndexError):
        start_size = 15
    app = CaroGame(root, board_size=start_size)
    app.center_window(WINDOW_SIZE + 150, WINDOW_SIZE + 40)
    root.mainloop()