import tkinter as tk
import random

GRID_SIZE = 4
CELL_SIZE = 120
PADDING = 10
GAP = 10
FONT = ("Helvetica", 36, "bold")
SMALL_FONT = ("Helvetica", 28, "bold")
TINY_FONT = ("Helvetica", 22, "bold")
BG_COLOR = "#bbada0"
EMPTY_COLOR = "#cdc1b4"

TILE_COLORS = {
    2:    ("#eee4da", "#776e65"),
    4:    ("#ede0c8", "#776e65"),
    8:    ("#f2b179", "#f9f6f2"),
    16:   ("#f59563", "#f9f6f2"),
    32:   ("#f67c5f", "#f9f6f2"),
    64:   ("#f65e3b", "#f9f6f2"),
    128:  ("#edcf72", "#f9f6f2"),
    256:  ("#edcc61", "#f9f6f2"),
    512:  ("#edc850", "#f9f6f2"),
    1024: ("#edc53f", "#f9f6f2"),
    2048: ("#edc22e", "#f9f6f2"),
    4096: ("#3c3a32", "#f9f6f2"),
    8192: ("#3c3a32", "#f9f6f2"),
}


class Game2048:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("2048")
        self.root.resizable(False, False)
        self.root.bind("<Key>", self._on_key)

        self.board = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.score = 0
        self.game_over = False
        self.won = False

        self._build_ui()
        self._add_tile()
        self._add_tile()
        self._draw()

    def _build_ui(self):
        top = tk.Frame(self.root)
        top.pack(padx=PADDING, pady=(PADDING, 0), fill="x")

        tk.Label(top, text="2048", font=("Helvetica", 40, "bold"), fg="#776e65").pack(side="left")

        score_frame = tk.Frame(top, bg="#8f7a66")
        score_frame.pack(side="right")
        tk.Label(score_frame, text="SCORE", font=("Helvetica", 12, "bold"),
                 fg="#eee4da", bg="#8f7a66").pack(padx=8, pady=(4, 0))
        self.score_label = tk.Label(score_frame, text="0", font=("Helvetica", 22, "bold"),
                                    fg="white", bg="#8f7a66")
        self.score_label.pack(padx=8, pady=(0, 4))

        canvas_size = GRID_SIZE * (CELL_SIZE + GAP) + PADDING * 2 - GAP
        self.canvas = tk.Canvas(self.root, width=canvas_size, height=canvas_size,
                                bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack(padx=PADDING, pady=PADDING)

        btn = tk.Frame(self.root)
        btn.pack(pady=(0, PADDING))
        tk.Button(btn, text="New Game", font=("Helvetica", 12), command=self._restart).pack()

    def _restart(self):
        self.board = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.score = 0
        self.game_over = False
        self.won = False
        self._add_tile()
        self._add_tile()
        self._draw()

    def _add_tile(self):
        empty = [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE)
                 if self.board[r][c] == 0]
        if empty:
            r, c = random.choice(empty)
            self.board[r][c] = 2 if random.random() < 0.9 else 4

    def _draw(self):
        self.canvas.delete("all")
        x0 = PADDING
        y0 = PADDING
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                x = x0 + c * (CELL_SIZE + GAP)
                y = y0 + r * (CELL_SIZE + GAP)
                val = self.board[r][c]
                if val:
                    bg, fg = TILE_COLORS.get(val, ("#3c3a32", "#f9f6f2"))
                else:
                    bg, fg = EMPTY_COLOR, None
                self.canvas.create_rectangle(
                    x, y, x + CELL_SIZE, y + CELL_SIZE, fill=bg, outline="")
                if val:
                    if val < 100:
                        font = FONT
                    elif val < 1000:
                        font = SMALL_FONT
                    else:
                        font = TINY_FONT
                    self.canvas.create_text(
                        x + CELL_SIZE / 2, y + CELL_SIZE / 2,
                        text=str(val), font=font, fill=fg)
        self.score_label.config(text=str(self.score))
        if self.game_over:
            self._overlay("Game Over!")
        elif self.won:
            self._overlay("You Win!")

    def _overlay(self, text):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        self.canvas.create_rectangle(
            0, 0, w, h, fill="#ffffff", outline="", stipple="gray50")
        self.canvas.create_text(
            w / 2, h / 2, text=text, font=("Helvetica", 40, "bold"), fill="#776e65")

    def _on_key(self, event):
        if self.game_over or self.won:
            if event.keysym.lower() == "r":
                self._restart()
            return

        key = event.keysym
        dirs = {"Left": (0, -1), "Right": (0, 1), "Up": (-1, 0), "Down": (1, 0)}
        if key in dirs:
            dr, dc = dirs[key]
            moved, gained = self._move(dr, dc)
            if moved:
                self.score += gained
                self._add_tile()
                self._draw()
                if not self._can_move():
                    self.game_over = True
                    self._draw()

    def _move(self, dr, dc):
        moved = False
        gained = 0
        merged = set()

        r_range = range(GRID_SIZE) if dr == 1 else range(GRID_SIZE - 1, -1, -1)
        c_range = range(GRID_SIZE) if dc == 1 else range(GRID_SIZE - 1, -1, -1)

        for r in r_range:
            for c in c_range:
                val = self.board[r][c]
                if val == 0:
                    continue
                cr, cc = r, c
                while True:
                    nr, nc = cr + dr, cc + dc
                    if not (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE):
                        break
                    if self.board[nr][nc] == 0:
                        cr, cc = nr, nc
                    elif self.board[nr][nc] == val and (nr, nc) not in merged:
                        cr, cc = nr, nc
                        break
                    else:
                        break
                if (cr, cc) != (r, c):
                    self.board[r][c] = 0
                    target = self.board[cr][cc]
                    if target == val:
                        merged.add((cr, cc))
                        self.board[cr][cc] = val * 2
                        gained += val * 2
                        if val * 2 == 2048:
                            self.won = True
                    else:
                        self.board[cr][cc] = val
                    moved = True
        return moved, gained

    def _can_move(self):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self.board[r][c] == 0:
                    return True
                if r + 1 < GRID_SIZE and self.board[r][c] == self.board[r + 1][c]:
                    return True
                if c + 1 < GRID_SIZE and self.board[r][c] == self.board[r][c + 1]:
                    return True
        return False

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    Game2048().run()
