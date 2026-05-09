import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import json
import os
import sys
import time
import threading
import random
from datetime import datetime, timedelta
import calendar
from PIL import Image

# 数据存储在用户目录下
USER_DIR = os.path.join(os.path.expanduser("~"), "DanTools")
APP_DIR = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
RESOURCE_DIR = getattr(sys, "_MEIPASS", APP_DIR)
JSON_FOLDER = USER_DIR
TODO_FILE = os.path.join(JSON_FOLDER, "todo_list.json")
DONE_FILE = os.path.join(JSON_FOLDER, "done_list.json")
PHRASE_FILE = os.path.join(JSON_FOLDER, "phrases.json")
CONFIG_FILE = os.path.join(JSON_FOLDER, "config.json")
WORK_LOG_FILE = os.path.join(APP_DIR, "已办工作日志.txt")
WECHAT_REWARD_IMAGE = os.path.join(RESOURCE_DIR, "assets", "wechat_reward.jpg")
ALIPAY_REWARD_IMAGE = os.path.join(RESOURCE_DIR, "assets", "alipay_reward.jpg")
REMINDER_MINUTES = 5
SOFTWARE_NAME = "蛋神工具箱"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# 深黑主题配色
COLORS = {
    "bg": "#1E1E1E",
    "surface": "#2B2B2B",
    "surface_hover": "#363636",
    "primary": "#2B79B3",
    "primary_hover": "#3A8BC4",
    "text": "#E0E0E0",
    "text_secondary": "#999999",
    "border": "#404040",
    "success": "#3D9662",
    "warning": "#D4A017",
    "danger": "#D44D4D",
}

MOTTO_LIST = [
    "蛋神冲鸭~(๑•̀ㅂ•́)و✧",
    "今日事今日毕~٩(˃̶͈̀৺˂̶͈́)و",
    "搞定待办，下班快乐~✨",
    "认真工作的蛋神超帅~(๑˃̵ᴗ˂̵)و",
    "小事稳扎，大事必成~(•̀ᴗ•́)و ̑̑"
]

if not os.path.exists(JSON_FOLDER):
    os.makedirs(JSON_FOLDER)

# 数字颜色配置
NUMBER_COLORS = {
    1: "#6AB7FF",
    2: "#7FFF6A",
    3: "#FF6A6A",
    4: "#6A9FFF",
    5: "#FF7F6A",
    6: "#6AFFFF",
    7: "#FF6AFF",
    8: "#FFFFFF",
}

class MinesweeperGame:
    def __init__(self, parent, colors, get_win_count, add_win):
        self.parent = parent
        self.COLORS = colors
        self.get_win_count = get_win_count
        self.add_win = add_win
        self.difficulties = {
            "l1": (9, 9, 10),
            "l2": (12, 12, 20),
            "l3": (16, 16, 40),
            "l4": (20, 20, 60),
            "l5": (30, 16, 99),
        }
        self.diff_names = {
            "l1": "入门",
            "l2": "简单",
            "l3": "中等",
            "l4": "困难",
            "l5": "地狱",
        }
        self.difficulty = "l1"
        self.rows, self.cols, self.num_mines = self.difficulties[self.difficulty]
        self.cell_data = []
        self.board_frame = None
        self.canvas = None
        self.cell_size = 22
        self.cell_pad = 1
        self.game_over = False
        self.won = False
        self.first_click = True
        self.flag_count = 0
        self.revealed_count = 0
        self.total_non_mines = 0
        self.start_time = None
        self.timer_job = None

        self.create_frame()

    def create_frame(self):
        self.mine_frame = ctk.CTkFrame(self.parent, fg_color=self.COLORS["bg"])

        # 顶部信息栏
        top_frame = ctk.CTkFrame(self.mine_frame, fg_color=self.COLORS["bg"], height=44)
        top_frame.pack(fill="x", pady=(6, 4), padx=3)
        top_frame.pack_propagate(False)

        self.mine_label = ctk.CTkLabel(top_frame, text=f"🥚 {self.num_mines}",
                                       font=("微软雅黑", 14, "bold"), text_color=self.COLORS["text"])
        self.mine_label.pack(side="left", padx=10)

        self.reset_btn = ctk.CTkButton(top_frame, text="新游戏", width=50, height=30,
                                        command=self.new_game, fg_color=self.COLORS["primary"],
                                        text_color="white", font=("微软雅黑", 11), corner_radius=5)
        self.reset_btn.pack(side="left", padx=5)

        self.restart_btn = ctk.CTkButton(top_frame, text="重开", width=50, height=30,
                                          command=self.restart_game, fg_color=self.COLORS["surface"],
                                          text_color=self.COLORS["text"], font=("微软雅黑", 11), corner_radius=5)
        self.restart_btn.pack(side="left", padx=2)

        self.win_label = ctk.CTkLabel(top_frame, text=f"胜利 {self.get_win_count()} 次",
                                       font=("微软雅黑", 12), text_color=self.COLORS["warning"])
        self.win_label.pack(side="left", padx=10)

        self.timer_label = ctk.CTkLabel(top_frame, text="时间 0",
                                         font=("微软雅黑", 14, "bold"), text_color=self.COLORS["text"])
        self.timer_label.pack(side="right", padx=10)

        self.boss_btn = ctk.CTkButton(top_frame, text="老板键", width=60, height=30,
                                       command=lambda: self.parent.iconify(), fg_color=self.COLORS["danger"],
                                       text_color="white", font=("微软雅黑", 10), corner_radius=5)
        self.boss_btn.pack(side="right", padx=5)

        # 难度选择
        diff_frame = ctk.CTkFrame(self.mine_frame, fg_color=self.COLORS["bg"], height=36)
        diff_frame.pack(fill="x", pady=(0, 4), padx=3)
        diff_frame.pack_propagate(False)

        diff_inner = ctk.CTkFrame(diff_frame, fg_color=self.COLORS["bg"])
        diff_inner.pack(expand=True)

        for diff in ["l1", "l2", "l3", "l4", "l5"]:
            is_active = diff == self.difficulty
            btn = ctk.CTkButton(diff_inner, text=self.diff_names[diff],
                               width=62, height=26, command=lambda d=diff: self.set_difficulty(d),
                               fg_color=self.COLORS["primary"] if is_active else self.COLORS["surface"],
                               text_color="white" if is_active else self.COLORS["text_secondary"],
                               font=("微软雅黑", 10), corner_radius=5)
            btn.pack(side="left", padx=2)
            setattr(self, f"diff_btn_{diff}", btn)

        # 游戏区域使用滚动容器，缩小窗口时仍可查看完整棋盘。
        self.game_frame = ctk.CTkScrollableFrame(
            self.mine_frame,
            fg_color=self.COLORS["bg"],
            scrollbar_button_color=self.COLORS["surface"],
            scrollbar_button_hover_color=self.COLORS["surface_hover"]
        )
        self.game_frame.pack(fill="both", expand=True, padx=3, pady=(4, 6))

        self.new_game()

    def refresh_win_label(self):
        self.win_label.configure(text=f"胜利 {self.get_win_count()} 次")

    def set_difficulty(self, diff):
        self.difficulty = diff
        for d in ["l1", "l2", "l3", "l4", "l5"]:
            is_active = d == diff
            getattr(self, f"diff_btn_{d}").configure(
                fg_color=self.COLORS["primary"] if is_active else self.COLORS["surface"],
                text_color="white" if is_active else self.COLORS["text_secondary"]
            )
        self.new_game()

    def new_game(self):
        self.game_over = False
        self.won = False
        self.first_click = True
        self.flag_count = 0
        self.revealed_count = 0
        self.rows, self.cols, self.num_mines = self.difficulties[self.difficulty]
        self.total_non_mines = self.rows * self.cols - self.num_mines

        if self.timer_job:
            self.parent.after_cancel(self.timer_job)
            self.timer_job = None

        self.timer_label.configure(text="时间 0")
        self.mine_label.configure(text=f"🥚 {self.num_mines}")
        self.reset_btn.configure(text="新游戏")

        self.create_cells()

    def restart_game(self):
        self.new_game()

    def create_cells(self):
        for widget in self.game_frame.winfo_children():
            widget.destroy()

        self.cell_pad = 1
        cell_size_map = {
            "l1": 28,
            "l2": 24,
            "l3": 22,
            "l4": 20,
            "l5": 20,
        }
        self.cell_size = cell_size_map.get(self.difficulty, 22)

        pitch = self.cell_size + self.cell_pad * 2
        board_w = self.cols * pitch
        board_h = self.rows * pitch
        self.board_frame = ctk.CTkFrame(self.game_frame, fg_color=self.COLORS["bg"],
                                        width=board_w, height=board_h)
        self.board_frame.pack(anchor="n", pady=(8, 12))
        self.board_frame.pack_propagate(False)

        self.cell_data = [[{
            "is_mine": False, "is_revealed": False,
            "is_flagged": False, "adjacent": 0
        } for _ in range(self.cols)] for _ in range(self.rows)]

        self.canvas = tk.Canvas(
            self.board_frame,
            width=board_w,
            height=board_h,
            bg=self.COLORS["bg"],
            highlightthickness=0,
            bd=0
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Button-1>", self._on_canvas_left)
        self.canvas.bind("<Button-3>", self._on_canvas_right)
        self.draw_board()

    def draw_board(self):
        if not self.canvas:
            return
        self.canvas.delete("all")
        for r in range(self.rows):
            for c in range(self.cols):
                self.draw_cell(r, c)

    def draw_cell(self, r, c):
        data = self.cell_data[r][c]
        pitch = self.cell_size + self.cell_pad * 2
        x1 = c * pitch + self.cell_pad
        y1 = r * pitch + self.cell_pad
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size

        if data["is_revealed"]:
            fill = self.COLORS["bg"]
            text = str(data["adjacent"]) if data["adjacent"] > 0 else ""
            text_color = NUMBER_COLORS.get(data["adjacent"], "#FFFFFF")
        elif data["is_flagged"]:
            fill = self.COLORS["warning"]
            text = "🚩"
            text_color = "white"
        else:
            fill = self.COLORS["surface"]
            text = ""
            text_color = self.COLORS["text"]

        if data["is_revealed"] and data["is_mine"]:
            fill = self.COLORS["danger"]
            text = "🥚"
            text_color = "white"

        self.canvas.delete(f"cell_{r}_{c}")
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=fill,
            outline=self.COLORS["border"],
            width=1,
            tags=f"cell_{r}_{c}"
        )
        if text:
            self.canvas.create_text(
                (x1 + x2) // 2,
                (y1 + y2) // 2,
                text=text,
                fill=text_color,
                font=("微软雅黑", max(9, self.cell_size // 2), "bold"),
                tags=f"cell_{r}_{c}"
            )

    def _event_to_cell(self, event):
        pitch = self.cell_size + self.cell_pad * 2
        c = int(event.x // pitch)
        r = int(event.y // pitch)
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return r, c
        return None

    def _on_canvas_left(self, event):
        cell = self._event_to_cell(event)
        if cell:
            self.on_left_click(*cell)

    def _on_canvas_right(self, event):
        cell = self._event_to_cell(event)
        if cell:
            self.on_right_click(*cell)

    def place_mines(self, exclude_r, exclude_c):
        exclude_set = set()
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                nr, nc = exclude_r + dr, exclude_c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    exclude_set.add((nr, nc))

        positions = []
        while len(positions) < self.num_mines:
            pos = (random.randint(0, self.rows-1), random.randint(0, self.cols-1))
            if pos not in exclude_set and pos not in positions:
                positions.append(pos)

        for r, c in positions:
            self.cell_data[r][c]["is_mine"] = True

        for r in range(self.rows):
            for c in range(self.cols):
                if not self.cell_data[r][c]["is_mine"]:
                    count = 0
                    for dr in [-1, 0, 1]:
                        for dc in [-1, 0, 1]:
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                                if self.cell_data[nr][nc]["is_mine"]:
                                    count += 1
                    self.cell_data[r][c]["adjacent"] = count

    def reveal(self, r, c):
        stack = [(r, c)]
        while stack:
            r, c = stack.pop()
            if not (0 <= r < self.rows and 0 <= c < self.cols):
                continue
            data = self.cell_data[r][c]
            if data["is_revealed"] or data["is_flagged"]:
                continue

            data["is_revealed"] = True
            self.revealed_count += 1

            if data["is_mine"]:
                self.draw_cell(r, c)
                return True

            adj = data["adjacent"]
            self.draw_cell(r, c)
            if adj == 0:
                # 迭代展开邻居
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr != 0 or dc != 0:
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                                if not self.cell_data[nr][nc]["is_revealed"]:
                                    stack.append((nr, nc))
        return False

    def on_left_click(self, r, c):
        if self.game_over:
            return
        data = self.cell_data[r][c]
        if data["is_revealed"] or data["is_flagged"]:
            return

        if self.first_click:
            self.first_click = False
            self.place_mines(r, c)
            self.start_timer()

        hit_mine = self.reveal(r, c)
        if hit_mine:
            self.end_game(False)
        elif self.revealed_count == self.total_non_mines:
            self.end_game(True)

    def on_right_click(self, r, c):
        if self.game_over:
            return
        data = self.cell_data[r][c]
        if data["is_revealed"]:
            return

        if data["is_flagged"]:
            data["is_flagged"] = False
            self.flag_count -= 1
        else:
            data["is_flagged"] = True
            self.flag_count += 1
        self.draw_cell(r, c)

        self.mine_label.configure(text=f"🥚 {self.num_mines - self.flag_count}")

    def start_timer(self):
        self.start_time = time.time()
        self.update_timer()

    def update_timer(self):
        if self.game_over or self.won:
            return
        elapsed = int(time.time() - self.start_time)
        self.timer_label.configure(text=f"时间 {elapsed}")
        self.timer_job = self.parent.after(1000, self.update_timer)

    def end_game(self, won):
        self.game_over = True
        self.won = won
        if self.timer_job:
            self.parent.after_cancel(self.timer_job)
            self.timer_job = None

        if not won:
            for r in range(self.rows):
                for c in range(self.cols):
                    if self.cell_data[r][c]["is_mine"]:
                        self.cell_data[r][c]["is_revealed"] = True
                        self.draw_cell(r, c)
            self.reset_btn.configure(text="失败")
            messagebox.showinfo("游戏结束", "踩到蛋了！游戏结束~")
        else:
            self.add_win()
            self.refresh_win_label()
            self.reset_btn.configure(text="胜利")
            elapsed = int(time.time() - self.start_time)
            messagebox.showinfo("胜利!", f"恭喜! 用时 {elapsed} 秒！")

class SnakeGame:
    def __init__(self, parent, colors):
        self.parent = parent
        self.COLORS = colors
        self.cols = 24
        self.rows = 18
        self.cell = 22
        self.score = 0
        self.best = 0
        self.snake = []
        self.egg = (0, 0)
        self.bad_egg = None
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.running = False
        self.paused = False
        self.loop_job = None
        self.countdown_job = None
        self.bad_egg_job = None
        self.bad_egg_expire_job = None
        self.countdown_left = 0

        self.create_frame()

    def create_frame(self):
        self.snake_frame = ctk.CTkFrame(self.parent, fg_color=self.COLORS["bg"])

        top_frame = ctk.CTkFrame(self.snake_frame, fg_color=self.COLORS["bg"], height=48)
        top_frame.pack(fill="x", pady=(8, 4), padx=3)
        top_frame.pack_propagate(False)

        self.score_label = ctk.CTkLabel(top_frame, text="分数 0",
                                        font=("微软雅黑", 14, "bold"), text_color=self.COLORS["text"])
        self.score_label.pack(side="left", padx=10)

        self.best_label = ctk.CTkLabel(top_frame, text="最高 0",
                                       font=("微软雅黑", 12), text_color=self.COLORS["warning"])
        self.best_label.pack(side="left", padx=10)

        ctk.CTkButton(top_frame, text="开始游戏", width=76, height=30, command=self.new_game,
                     fg_color=self.COLORS["primary"], hover_color=self.COLORS["primary_hover"],
                     text_color="white", font=("微软雅黑", 11), corner_radius=5).pack(side="left", padx=5)

        ctk.CTkButton(top_frame, text="暂停", width=58, height=30, command=self.toggle_pause,
                     fg_color=self.COLORS["surface"], text_color=self.COLORS["text"],
                     font=("微软雅黑", 11), corner_radius=5).pack(side="left", padx=2)

        hint = ctk.CTkLabel(top_frame, text="方向键 / WASD 控制",
                            font=("微软雅黑", 10), text_color=self.COLORS["text_secondary"])
        hint.pack(side="right", padx=10)

        body = ctk.CTkFrame(self.snake_frame, fg_color=self.COLORS["bg"])
        body.pack(fill="both", expand=True, padx=3, pady=(4, 8))

        width = self.cols * self.cell
        height = self.rows * self.cell
        board = ctk.CTkFrame(body, fg_color=self.COLORS["bg"], width=width, height=height)
        board.pack(anchor="n", pady=(8, 0))
        board.pack_propagate(False)

        self.canvas = tk.Canvas(board, width=width, height=height, bg="#171717",
                                highlightthickness=1, highlightbackground=self.COLORS["border"])
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Button-1>", lambda _e: self.focus_keys())
        self.bind_keys()
        self.new_game()

    def bind_keys(self):
        for key in ("<Up>", "<Down>", "<Left>", "<Right>", "w", "W", "s", "S", "a", "A", "d", "D"):
            self.parent.bind(key, self.on_key)

    def focus_keys(self):
        self.parent.focus_force()

    def new_game(self):
        self.stop_all_jobs()
        mid = (self.cols // 2, self.rows // 2)
        self.snake = [mid, (mid[0] - 1, mid[1]), (mid[0] - 2, mid[1])]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.bad_egg = None
        self.running = True
        self.paused = False
        self.spawn_egg()
        self.draw()
        self.start_countdown()

    def stop_loop(self):
        if self.loop_job:
            self.parent.after_cancel(self.loop_job)
            self.loop_job = None

    def stop_all_jobs(self):
        for attr in ("loop_job", "countdown_job", "bad_egg_job", "bad_egg_expire_job"):
            job = getattr(self, attr)
            if job:
                self.parent.after_cancel(job)
                setattr(self, attr, None)

    def start_countdown(self):
        self.countdown_left = 3
        self.draw()
        self.draw_message(str(self.countdown_left))
        self.countdown_job = self.parent.after(1000, self.countdown_tick)

    def countdown_tick(self):
        self.countdown_left -= 1
        if self.countdown_left > 0:
            self.draw()
            self.draw_message(str(self.countdown_left))
            self.countdown_job = self.parent.after(1000, self.countdown_tick)
            return
        self.countdown_job = None
        self.draw()
        self.schedule_bad_egg()
        self.schedule_tick()

    def schedule_tick(self):
        self.stop_loop()
        if self.running and not self.paused:
            self.loop_job = self.parent.after(self.current_delay(), self.tick)

    def current_delay(self):
        grow_count = max(0, len(self.snake) - 3)
        return max(140, 240 - grow_count * 5)

    def toggle_pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        if self.paused:
            self.stop_loop()
            self.draw_message("已暂停")
        else:
            self.draw()
            self.schedule_tick()
            if self.bad_egg_job is None and self.bad_egg is None:
                self.schedule_bad_egg()

    def on_key(self, event):
        mapping = {
            "Up": (0, -1), "w": (0, -1), "W": (0, -1),
            "Down": (0, 1), "s": (0, 1), "S": (0, 1),
            "Left": (-1, 0), "a": (-1, 0), "A": (-1, 0),
            "Right": (1, 0), "d": (1, 0), "D": (1, 0),
        }
        new_dir = mapping.get(event.keysym)
        if not new_dir:
            return
        if (new_dir[0] + self.direction[0], new_dir[1] + self.direction[1]) == (0, 0):
            return
        self.next_direction = new_dir

    def spawn_egg(self):
        empty = self.empty_cells(exclude_bad=True)
        self.egg = random.choice(empty) if empty else (-1, -1)

    def empty_cells(self, exclude_bad=False):
        blocked = set(self.snake)
        blocked.add(self.egg)
        if exclude_bad and self.bad_egg:
            blocked.add(self.bad_egg)
        return [
            (x, y)
            for x in range(self.cols)
            for y in range(self.rows)
            if (x, y) not in blocked
        ]

    def schedule_bad_egg(self):
        if not self.running or self.paused or self.bad_egg_job:
            return
        delay = random.randint(6500, 9500)
        self.bad_egg_job = self.parent.after(delay, self.spawn_bad_egg)

    def spawn_bad_egg(self):
        self.bad_egg_job = None
        if not self.running or self.paused:
            self.schedule_bad_egg()
            return
        empty = self.empty_cells(exclude_bad=False)
        self.bad_egg = random.choice(empty) if empty else None
        self.draw()
        self.bad_egg_expire_job = self.parent.after(4000, self.clear_bad_egg)

    def clear_bad_egg(self):
        self.bad_egg_expire_job = None
        self.bad_egg = None
        self.draw()
        self.schedule_bad_egg()

    def tick(self):
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = ((head_x + dx) % self.cols, (head_y + dy) % self.rows)

        hit_self = new_head in self.snake[:-1]
        if hit_self:
            self.running = False
            self.stop_all_jobs()
            self.best = max(self.best, self.score)
            self.best_label.configure(text=f"最高 {self.best}")
            self.draw()
            self.draw_message("游戏结束")
            return

        self.snake.insert(0, new_head)
        if new_head == self.egg:
            self.score += 1
            self.spawn_egg()
        elif self.bad_egg and new_head == self.bad_egg:
            self.bad_egg = None
            if self.bad_egg_expire_job:
                self.parent.after_cancel(self.bad_egg_expire_job)
                self.bad_egg_expire_job = None
            if len(self.snake) > 3:
                self.snake.pop()
                self.snake.pop()
            else:
                self.snake.pop()
            self.schedule_bad_egg()
        else:
            self.snake.pop()

        self.draw()
        self.schedule_tick()

    def draw(self):
        self.canvas.delete("all")
        self.score_label.configure(text=f"分数 {self.score}")

        for x in range(self.cols):
            for y in range(self.rows):
                x1 = x * self.cell
                y1 = y * self.cell
                self.canvas.create_rectangle(x1, y1, x1 + self.cell, y1 + self.cell,
                                             fill="#1D1D1D", outline="#242424")

        egg_x, egg_y = self.egg
        if egg_x >= 0:
            self.draw_round_cell(egg_x, egg_y, self.COLORS["warning"], "蛋")

        if self.bad_egg:
            self.draw_round_cell(self.bad_egg[0], self.bad_egg[1], self.COLORS["danger"], "臭")

        for idx, (x, y) in enumerate(self.snake):
            fill = self.COLORS["primary"] if idx == 0 else self.COLORS["success"]
            self.draw_round_cell(x, y, fill, "" if idx else "头")

    def draw_round_cell(self, x, y, fill, text):
        pad = 3
        x1 = x * self.cell + pad
        y1 = y * self.cell + pad
        x2 = (x + 1) * self.cell - pad
        y2 = (y + 1) * self.cell - pad
        self.canvas.create_oval(x1, y1, x2, y2, fill=fill, outline="")
        if text:
            self.canvas.create_text((x1 + x2) // 2, (y1 + y2) // 2,
                                    text=text, fill="white", font=("微软雅黑", 8, "bold"))

    def draw_message(self, text):
        self.canvas.create_text(
            self.cols * self.cell // 2,
            self.rows * self.cell // 2,
            text=text,
            fill="white",
            font=("微软雅黑", 22, "bold")
        )

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(SOFTWARE_NAME)
        self.configure(fg_color=COLORS["bg"])

        self.is_topmost = False
        self.todo_list = self.load_todos()
        self.done_list = self.load_done_items()
        self.export_work_log()
        self.phrases = self.load_phrases()
        self.is_running = True
        self.current_tab = ctk.IntVar(value=0)
        self.phrase_selected = None
        self.todo_selected = None
        self.done_selected = None
        self.done_window = None
        self.done_inner = None
        self.reward_window = None
        self.reward_images = []

        # 加载窗口配置
        self.load_window_config()
        # 统一窗口尺寸
        self.geometry("680x560")

        self.create_widgets()
        self.start_reminder_check()

    def load_todos(self):
        try:
            with open(TODO_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []

    def save_todos(self):
        if not os.path.exists(JSON_FOLDER):
            os.makedirs(JSON_FOLDER)
        try:
            with open(TODO_FILE, "w", encoding="utf-8") as f:
                json.dump(self.todo_list, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存待办失败: {e}")

    def load_done_items(self):
        try:
            if os.path.exists(DONE_FILE):
                with open(DONE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        except:
            pass
        return []

    def save_done_items(self):
        if not os.path.exists(JSON_FOLDER):
            os.makedirs(JSON_FOLDER)
        try:
            with open(DONE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.done_list, f, ensure_ascii=False, indent=2)
            self.export_work_log()
        except Exception as e:
            print(f"保存已办失败: {e}")

    def export_work_log(self):
        try:
            rows = sorted(
                self.done_list,
                key=lambda item: item.get("completed_time", ""),
                reverse=True
            )
            lines = ["蛋神工具箱 - 已办工作日志", "=" * 28, ""]
            current_date = None
            for item in rows:
                completed = item.get("completed_time", "")
                date_key = completed[:10] if completed else "未记录日期"
                if date_key != current_date:
                    current_date = date_key
                    lines.append(f"[{current_date}]")
                content = item.get("content", "").replace("\n", " ").strip()
                finish_time = completed[11:] if len(completed) > 10 else completed
                lines.append(f"完成时间：{finish_time}")
                lines.append(f"完成任务：{content}")
                lines.append("")

            with open(WORK_LOG_FILE, "w", encoding="utf-8") as f:
                f.write("\n".join(lines).rstrip() + "\n")
        except Exception as e:
            print(f"导出工作日志失败: {e}")

    def load_phrases(self):
        try:
            if os.path.exists(PHRASE_FILE):
                with open(PHRASE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        except:
            pass
        return []

    def save_phrases(self):
        if not os.path.exists(JSON_FOLDER):
            os.makedirs(JSON_FOLDER)
        try:
            with open(PHRASE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.phrases, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存话术失败: {e}")

    def load_window_config(self):
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    config = json.load(f)
                # 恢复窗口大小和位置
                geom = config.get("geometry", "580x480")
                self.geometry(geom)
                # 恢复置顶状态
                if config.get("topmost"):
                    self.attributes("-topmost", True)
                    self.is_topmost = True
                    # 稍后会在create_widgets中更新按钮文字
                # 恢复扫雷获胜次数
                self.mine_wins = config.get("mine_wins", 0)
                return config
        except:
            pass
        self.geometry("580x480")
        self.mine_wins = 0
        return {}

    def save_window_config(self):
        try:
            if not os.path.exists(JSON_FOLDER):
                os.makedirs(JSON_FOLDER)
            config = {
                "geometry": self.geometry(),
                "topmost": self.is_topmost,
                "mine_wins": self.mine_wins
            }
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置失败: {e}")

    def toggle_topmost(self):
        self.is_topmost = not self.is_topmost
        self.attributes("-topmost", self.is_topmost)
        self.top_btn.configure(text="已置顶 ✓" if self.is_topmost else "置顶")
        self.save_window_config()

    def _add_mine_win(self):
        self.mine_wins += 1
        self.save_window_config()

    def create_widgets(self):
        # 标题栏
        title_frame = ctk.CTkFrame(self, height=62, fg_color=COLORS["surface"])
        title_frame.pack(fill="x", padx=0, pady=0)
        title_frame.pack_propagate(False)

        self.top_btn = ctk.CTkButton(title_frame, text="置顶", width=70, height=28,
                                     command=self.toggle_topmost, fg_color=COLORS["primary"],
                                     text_color="white", hover_color=COLORS["primary_hover"],
                                     font=("微软雅黑", 10), corner_radius=5)
        self.top_btn.pack(side="right", padx=(0, 14), pady=16)
        self.top_btn.configure(text="已置顶 ✓" if self.is_topmost else "置顶")

        # Tab切换区域
        tab_frame = ctk.CTkFrame(title_frame, height=44, fg_color=COLORS["surface"])
        tab_frame.pack(side="left", fill="x", expand=True, padx=(15, 8), pady=9)
        tab_frame.pack_propagate(False)

        self.tab_todo = ctk.CTkButton(tab_frame, text="📋 待办列表", width=122, height=32,
                                       command=lambda: self.switch_tab(0),
                                       fg_color=COLORS["primary"], text_color="white",
                                       font=("微软雅黑", 11), corner_radius=6)
        self.tab_todo.pack(side="left", padx=(0, 6), pady=6)

        self.tab_phrase = ctk.CTkButton(tab_frame, text="📋 话术粘贴", width=122, height=32,
                                        command=lambda: self.switch_tab(1),
                                        fg_color=COLORS["surface"], text_color=COLORS["text_secondary"],
                                        font=("微软雅黑", 11), corner_radius=6)
        self.tab_phrase.pack(side="left", padx=5, pady=6)

        self.tab_mine = ctk.CTkButton(tab_frame, text="🥚 扫蛋", width=104, height=32,
                                       command=lambda: self.switch_tab(2),
                                       fg_color=COLORS["surface"], text_color=COLORS["text_secondary"],
                                       font=("微软雅黑", 11), corner_radius=6)
        self.tab_mine.pack(side="left", padx=5, pady=6)

        self.tab_snake = ctk.CTkButton(tab_frame, text="🥚 贪吃蛋", width=112, height=32,
                                       command=lambda: self.switch_tab(3),
                                       fg_color=COLORS["surface"], text_color=COLORS["text_secondary"],
                                       font=("微软雅黑", 11), corner_radius=6)
        self.tab_snake.pack(side="left", padx=(5, 0), pady=6)

        # 待办区域
        self.todo_frame = ctk.CTkFrame(self, fg_color=COLORS["bg"])
        self.todo_frame.pack(fill="both", expand=True, padx=15, pady=(8, 5))

        self.stats_frame = ctk.CTkFrame(self.todo_frame, fg_color=COLORS["surface"], corner_radius=8)
        self.stats_frame.pack(fill="x", pady=(6, 6), padx=3)

        self.completion_label = ctk.CTkLabel(self.stats_frame, text="完成率 0%",
                                             font=("微软雅黑", 12, "bold"), text_color=COLORS["text"])
        self.completion_label.pack(side="left", padx=14, pady=10)

        self.today_todo_label = ctk.CTkLabel(self.stats_frame, text="今日待办 0 件",
                                             font=("微软雅黑", 11), text_color=COLORS["text_secondary"])
        self.today_todo_label.pack(side="left", padx=14, pady=10)

        self.avg_finish_label = ctk.CTkLabel(self.stats_frame, text="平均完成耗时 -",
                                             font=("微软雅黑", 11), text_color=COLORS["text_secondary"])
        self.avg_finish_label.pack(side="left", padx=14, pady=10)

        action_frame = ctk.CTkFrame(self.todo_frame, fg_color=COLORS["bg"])
        action_frame.pack(fill="x", pady=(6, 4), padx=3)

        ctk.CTkButton(action_frame, text="已办列表", width=76, height=28, command=self.show_done_window,
                     fg_color=COLORS["surface"], text_color=COLORS["text"], font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(action_frame, text="＋ 新增", width=70, height=28, command=self.add_todo,
                     fg_color=COLORS["primary"], text_color="white", font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(action_frame, text="编辑", width=55, height=28, command=self.edit_todo,
                     fg_color=COLORS["primary"], text_color="white", font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(action_frame, text="完成", width=55, height=28, command=self.delete_todo,
                     fg_color=COLORS["success"], text_color="white", font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(action_frame, text="删除", width=55, height=28, command=self.delete_todo_perm,
                     fg_color=COLORS["danger"], text_color="white", font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(action_frame, text="刷新", width=55, height=28, command=self.refresh_list,
                     fg_color=COLORS["surface"], text_color=COLORS["text"], font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(action_frame, text="赞赏", width=60, height=28, command=self.show_reward_window,
                     fg_color=COLORS["warning"], text_color="white", font=("微软雅黑", 10, "bold"),
                     corner_radius=5).pack(side="right", padx=2)

        self.todo_scroll = ctk.CTkScrollableFrame(self.todo_frame, fg_color=COLORS["bg"],
                                                   scrollbar_button_color=COLORS["surface"],
                                                   scrollbar_button_hover_color=COLORS["surface_hover"])
        self.todo_scroll.pack(fill="both", expand=True, padx=3, pady=(4, 6))
        self.todo_inner = self.todo_scroll

        # 话术区域 (初始隐藏)
        self.phrase_frame = ctk.CTkFrame(self, fg_color=COLORS["bg"])

        phrase_action = ctk.CTkFrame(self.phrase_frame, fg_color=COLORS["bg"])
        phrase_action.pack(fill="x", pady=(6, 4), padx=3)

        ctk.CTkButton(phrase_action, text="＋ 添加话术", width=80, height=28, command=self.add_phrase,
                     fg_color=COLORS["primary"], text_color="white", font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(phrase_action, text="选定", width=55, height=28, command=self.select_phrase,
                     fg_color=COLORS["primary"], text_color="white", font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(phrase_action, text="编辑", width=55, height=28, command=self.edit_phrase,
                     fg_color=COLORS["surface"], text_color=COLORS["text"], font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(phrase_action, text="删除", width=55, height=28, command=self.delete_phrase,
                     fg_color=COLORS["danger"], text_color="white", font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)

        phrase_scroll = ctk.CTkScrollableFrame(self.phrase_frame, fg_color=COLORS["bg"],
                                                scrollbar_button_color=COLORS["surface"],
                                                scrollbar_button_hover_color=COLORS["surface_hover"])
        phrase_scroll.pack(fill="both", expand=True, padx=3, pady=(4, 6))
        self.phrase_inner = phrase_scroll

        # 扫雷区域
        self.minesweeper = MinesweeperGame(self, COLORS,
                                           get_win_count=lambda: self.mine_wins,
                                           add_win=lambda: self._add_mine_win())
        self.mine_frame = self.minesweeper.mine_frame

        # 贪吃蛋区域
        self.snake_game = SnakeGame(self, COLORS)
        self.snake_frame = self.snake_game.snake_frame

        # 状态栏
        self.status_var = ctk.CTkLabel(self, text="", height=24, fg_color=COLORS["surface"],
                                        text_color=COLORS["text_secondary"], font=("微软雅黑", 10),
                                        anchor="w", padx=15)
        self.status_var.pack(fill="x", padx=0, pady=(0, 0))

        self.refresh_list()
        self.refresh_phrase_list()
        self.refresh_status()

    def switch_tab(self, tab):
        self.current_tab.set(tab)
        if tab == 0:
            self.todo_frame.pack(fill="both", expand=True, padx=15, pady=(8, 5))
            self.phrase_frame.pack_forget()
            self.mine_frame.pack_forget()
            self.snake_frame.pack_forget()
            self.tab_todo.configure(fg_color=COLORS["primary"], text_color="white")
            self.tab_phrase.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
            self.tab_mine.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
            self.tab_snake.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
        elif tab == 1:
            self.todo_frame.pack_forget()
            self.phrase_frame.pack(fill="both", expand=True, padx=15, pady=(8, 5))
            self.mine_frame.pack_forget()
            self.snake_frame.pack_forget()
            self.tab_todo.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
            self.tab_phrase.configure(fg_color=COLORS["primary"], text_color="white")
            self.tab_mine.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
            self.tab_snake.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
        elif tab == 2:
            self.todo_frame.pack_forget()
            self.phrase_frame.pack_forget()
            self.mine_frame.pack(fill="both", expand=True, padx=15, pady=(8, 5))
            self.snake_frame.pack_forget()
            self.tab_todo.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
            self.tab_phrase.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
            self.tab_mine.configure(fg_color=COLORS["primary"], text_color="white")
            self.tab_snake.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
        else:
            self.todo_frame.pack_forget()
            self.phrase_frame.pack_forget()
            self.mine_frame.pack_forget()
            self.snake_frame.pack(fill="both", expand=True, padx=15, pady=(8, 5))
            self.tab_todo.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
            self.tab_phrase.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
            self.tab_mine.configure(fg_color=COLORS["surface"], text_color=COLORS["text_secondary"])
            self.tab_snake.configure(fg_color=COLORS["primary"], text_color="white")
            self.snake_game.focus_keys()
        self.refresh_status()

    def refresh_status(self):
        if self.current_tab.get() == 0:
            self.status_var.configure(text=f"  待办 {len(self.todo_list)} 项  |  {random.choice(MOTTO_LIST)}")
        elif self.current_tab.get() == 1:
            sel_text = f" | 已选第 {self.phrase_selected + 1} 条" if self.phrase_selected is not None else ""
            self.status_var.configure(text=f"  话术 {len(self.phrases)} 条{sel_text}")
        elif self.current_tab.get() == 2:
            self.status_var.configure(text=f"  扫蛋  |  胜利 {self.mine_wins} 次")
        else:
            self.status_var.configure(text="  贪吃蛋  |  方向键 / WASD 控制")

    def update_work_stats(self):
        if not hasattr(self, "completion_label"):
            return

        self.done_list = self.load_done_items()
        total_count = len(self.todo_list) + len(self.done_list)
        completion_rate = int(round(len(self.done_list) / total_count * 100)) if total_count else 0

        today = datetime.now().date()
        today_count = 0
        for todo in self.todo_list:
            for field in ("deadline", "created_time"):
                try:
                    value = todo.get(field, "")
                    if not value:
                        continue
                    fmt = "%Y-%m-%d %H:%M:%S" if len(value) > 16 else "%Y-%m-%d %H:%M"
                    if datetime.strptime(value, fmt).date() == today:
                        today_count += 1
                        break
                except:
                    continue

        durations = []
        for item in self.done_list:
            try:
                created = item.get("created_time", "")
                completed = item.get("completed_time", "")
                if not created or not completed:
                    continue
                created_fmt = "%Y-%m-%d %H:%M:%S" if len(created) > 16 else "%Y-%m-%d %H:%M"
                completed_fmt = "%Y-%m-%d %H:%M:%S" if len(completed) > 16 else "%Y-%m-%d %H:%M"
                diff = datetime.strptime(completed, completed_fmt) - datetime.strptime(created, created_fmt)
                if diff.total_seconds() >= 0:
                    durations.append(diff.total_seconds())
            except:
                continue

        if durations:
            avg_minutes = sum(durations) / len(durations) / 60
            if avg_minutes < 60:
                avg_text = f"平均完成耗时 {avg_minutes:.0f} 分钟"
            else:
                avg_text = f"平均完成耗时 {avg_minutes / 60:.1f} 小时"
        else:
            avg_text = "平均完成耗时 -"

        self.completion_label.configure(text=f"完成率 {completion_rate}%")
        self.today_todo_label.configure(text=f"今日待办 {today_count} 件")
        self.avg_finish_label.configure(text=avg_text)

    def refresh_list(self):
        for widget in self.todo_inner.winfo_children():
            widget.destroy()

        self.todo_list = self.load_todos()
        current_selected = self.todo_selected
        now = datetime.now()

        for idx, todo in enumerate(self.todo_list):
            try:
                deadline = datetime.strptime(todo["deadline"], "%Y-%m-%d %H:%M")
                if now > deadline:
                    status = "已逾期"
                    status_color = COLORS["danger"]
                elif (deadline - now) <= timedelta(minutes=REMINDER_MINUTES):
                    status = "即将到期"
                    status_color = COLORS["warning"]
                else:
                    status = "进行中"
                    status_color = COLORS["success"]
            except:
                status = "进行中"
                status_color = COLORS["success"]

            card = ctk.CTkFrame(self.todo_inner, fg_color=COLORS["surface"], corner_radius=8,
                               border_width=2, border_color=COLORS["border"])
            card.pack(fill="x", padx=4, pady=3, ipady=6)

            card._todo_idx = idx
            is_selected = (idx == current_selected)

            main_frame = ctk.CTkFrame(card, fg_color="transparent")
            main_frame.pack(fill="x", padx=12, pady=0)

            check_text = "●" if is_selected else "○"
            check_color = COLORS["primary"] if is_selected else COLORS["text_secondary"]
            check_btn = ctk.CTkButton(main_frame, text=check_text, width=24, height=24,
                                      fg_color="transparent", text_color=check_color,
                                      font=("微软雅黑", 14), hover_color=COLORS["surface_hover"],
                                      command=lambda i=idx: self.do_select_todo(i))
            check_btn.pack(side="left", padx=(0, 10), pady=0)

            content_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
            content_frame.pack(side="left", fill="both", expand=True)

            ctk.CTkLabel(content_frame, text=todo["content"],
                        font=("微软雅黑", 12, "bold"), text_color=COLORS["text"],
                        fg_color="transparent", anchor="w").pack(anchor="w", pady=(2, 0))

            ctk.CTkLabel(content_frame, text=f"{todo['deadline']}  {status}",
                        font=("微软雅黑", 9), text_color=status_color,
                        fg_color="transparent", anchor="w").pack(anchor="w", pady=(1, 0))

            card.bind("<Button-1>", lambda e, i=idx: self.do_select_todo(i))

        self.todo_selected = current_selected
        self.update_work_stats()
        self.refresh_status()

    def do_select_todo(self, idx):
        self.todo_selected = idx
        self.refresh_list()

    def refresh_phrase_list(self):
        for widget in self.phrase_inner.winfo_children():
            widget.destroy()

        for i, phrase in enumerate(self.phrases):
            is_selected = (i == self.phrase_selected)
            card = ctk.CTkFrame(self.phrase_inner, fg_color=COLORS["surface"], corner_radius=8,
                               border_width=2, border_color=COLORS["primary"] if is_selected else COLORS["border"])
            card.pack(fill="x", padx=4, pady=3, ipady=6)

            card._phrase_idx = i

            btn = ctk.CTkButton(card, text=phrase["text"], height=36,
                               fg_color=COLORS["surface"], text_color=COLORS["text"],
                               font=("微软雅黑", 12), corner_radius=6,
                               command=lambda p=phrase, idx=i: self.do_copy_phrase(p, idx),
                               hover_color=COLORS["surface_hover"], anchor="center")
            btn.pack(fill="x", padx=10, pady=6)

        self.refresh_status()

    def do_copy_phrase(self, phrase, idx):
        self.phrase_selected = idx
        self.refresh_phrase_list()
        try:
            self.clipboard_clear()
            self.clipboard_append(phrase["text"])
            self.update()
            self.status_var.configure(text=f"  话术 {len(self.phrases)} 条 | 已复制第 {idx + 1} 条到剪贴板")
        except Exception as e:
            messagebox.showwarning("提示", f"复制到剪贴板失败：{e}")

    def select_phrase(self):
        if self.phrase_selected is None:
            messagebox.showwarning("提示", "请先点击选择话术哦~")
            return
        messagebox.showinfo("已选定", f"已选定第 {self.phrase_selected + 1} 条话术")

    def pick_datetime(self):
        pick_win = ctk.CTkToplevel(self)
        pick_win.title("选择日期和时间")
        pick_win.geometry("380x450")
        pick_win.resizable(False, False)
        pick_win.attributes("-topmost", True)
        pick_win.grab_set()
        pick_win.configure(fg_color=COLORS["bg"])

        x = self.winfo_x() + (self.winfo_width() - 380) // 2
        y = self.winfo_y() + (self.winfo_height() - 450) // 2
        pick_win.geometry(f"380x450+{x}+{y}")

        now = datetime.now()
        year = [now.year]
        month = [now.month]
        selected_date = [None]
        selected_hour = [now.hour]

        ctk.CTkLabel(pick_win, text="选择日期和时间", font=("微软雅黑", 14, "bold"),
                    text_color=COLORS["text"]).pack(pady=(15, 8))

        cal_card = ctk.CTkFrame(pick_win, fg_color=COLORS["surface"], corner_radius=10)
        cal_card.pack(fill="x", padx=15, pady=(0, 8))

        cal_frame = ctk.CTkFrame(cal_card, fg_color=COLORS["surface"])
        cal_frame.pack(padx=10, pady=10)

        def show_calendar():
            for w in cal_frame.winfo_children():
                w.destroy()

            def last_month():
                month[0] -= 1
                if month[0] < 1:
                    month[0] = 12
                    year[0] -= 1
                date_label.configure(text=f"{year[0]}年{month[0]}月")
                show_calendar()

            def next_month():
                month[0] += 1
                if month[0] > 12:
                    month[0] = 1
                    year[0] += 1
                date_label.configure(text=f"{year[0]}年{month[0]}月")
                show_calendar()

            top_frame = ctk.CTkFrame(cal_frame, fg_color=COLORS["surface"])
            top_frame.pack()
            ctk.CTkButton(top_frame, text="◀", width=26, height=24, command=last_month,
                         fg_color=COLORS["primary"], text_color="white", corner_radius=4,
                         font=("微软雅黑", 10)).pack(side="left", padx=5)
            date_label = ctk.CTkLabel(top_frame, text=f"{year[0]}年{month[0]}月",
                                      font=("微软雅黑", 12, "bold"), text_color=COLORS["text"])
            date_label.pack(side="left", padx=8)
            ctk.CTkButton(top_frame, text="▶", width=26, height=24, command=next_month,
                         fg_color=COLORS["primary"], text_color="white", corner_radius=4,
                         font=("微软雅黑", 10)).pack(side="left", padx=5)

            weeks = ["日", "一", "二", "三", "四", "五", "六"]
            week_frame = ctk.CTkFrame(cal_frame, fg_color=COLORS["surface"])
            week_frame.pack(pady=(5, 0))
            for w in weeks:
                ctk.CTkLabel(week_frame, text=w, width=3, font=("微软雅黑", 9),
                            text_color=COLORS["text_secondary"]).pack(side="left", padx=2)

            cal_data = calendar.monthcalendar(year[0], month[0])
            cal_grid = ctk.CTkFrame(cal_frame, fg_color=COLORS["surface"])
            cal_grid.pack(pady=5)

            def select_day(day):
                selected_date[0] = f"{year[0]}-{month[0]:02d}-{day:02d}"
                show_calendar()

            for row, week in enumerate(cal_data):
                for col, day in enumerate(week):
                    if day == 0:
                        ctk.CTkLabel(cal_grid, text="", width=4, height=1).grid(row=row, column=col, padx=1, pady=1)
                    else:
                        is_selected = selected_date[0] == f"{year[0]}-{month[0]:02d}-{day:02d}"
                        ctk.CTkButton(cal_grid, text=str(day), width=4, height=1,
                                     command=lambda d=day: select_day(d),
                                     fg_color=COLORS["primary"] if is_selected else COLORS["surface"],
                                     text_color="white" if is_selected else COLORS["text"],
                                     corner_radius=4, font=("微软雅黑", 9),
                                     hover_color=None).grid(row=row, column=col, padx=1, pady=1)

        show_calendar()

        hour_card = ctk.CTkFrame(pick_win, fg_color=COLORS["surface"], corner_radius=10)
        hour_card.pack(fill="x", padx=15, pady=(0, 8))

        ctk.CTkLabel(hour_card, text="选择小时", font=("微软雅黑", 11, "bold"),
                    text_color=COLORS["text"]).pack(pady=(8, 5))

        hour_grid = ctk.CTkFrame(hour_card, fg_color=COLORS["surface"])
        hour_grid.pack(padx=10, pady=5)

        hour_btns = {}
        for h in range(24):
            row = h // 6
            col = h % 6
            is_selected = selected_hour[0] == h
            btn = ctk.CTkButton(hour_grid, text=f"{h:02d}", width=4, height=1,
                               command=lambda h=h: (selected_hour.__setitem__(0, h), update_hours()),
                               fg_color=COLORS["primary"] if is_selected else COLORS["surface"],
                               text_color="white" if is_selected else COLORS["text"],
                               corner_radius=4, font=("微软雅黑", 9), hover_color=None)
            btn.grid(row=row, column=col, padx=2, pady=2)
            hour_btns[h] = btn

        def update_hours():
            for h, btn in hour_btns.items():
                is_sel = selected_hour[0] == h
                btn.configure(fg_color=COLORS["primary"] if is_sel else COLORS["surface"],
                            text_color="white" if is_sel else COLORS["text"])

        def on_cancel():
            selected_date[0] = None
            pick_win.destroy()

        def confirm():
            if not selected_date[0]:
                messagebox.showwarning("提示", "请先选择日期哦~")
                return
            pick_win.destroy()

        btn_frame = ctk.CTkFrame(pick_win, fg_color=COLORS["bg"])
        btn_frame.pack(fill="x", padx=15, pady=(0, 12))

        ctk.CTkButton(btn_frame, text="取消", width=90, height=34, command=on_cancel,
                     fg_color=COLORS["surface"], text_color=COLORS["text"], font=("微软雅黑", 11),
                     corner_radius=6).pack(side="left", expand=True, padx=5)

        ctk.CTkButton(btn_frame, text="确认", width=90, height=34, command=confirm,
                     fg_color=COLORS["primary"], text_color="white", font=("微软雅黑", 11, "bold"),
                     corner_radius=6).pack(side="right", expand=True, padx=5)

        self.wait_window(pick_win)

        if selected_date[0]:
            return f"{selected_date[0]} {selected_hour[0]:02d}:00"
        return None

    def create_input_dialog(self, title, prompt, initial=""):
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.geometry("480x280")
        dialog.resizable(False, False)
        dialog.attributes("-topmost", True)
        dialog.grab_set()
        dialog.configure(fg_color=COLORS["bg"])

        x = self.winfo_x() + (self.winfo_width() - 480) // 2
        y = self.winfo_y() + (self.winfo_height() - 280) // 2
        dialog.geometry(f"480x280+{x}+{y}")

        ctk.CTkLabel(dialog, text=title, font=("微软雅黑", 15, "bold"),
                    text_color=COLORS["text"]).pack(pady=(18, 5))
        ctk.CTkLabel(dialog, text=prompt, font=("微软雅黑", 10),
                    text_color=COLORS["text_secondary"]).pack(pady=(0, 8))

        text_box = ctk.CTkTextbox(dialog, font=("微软雅黑", 12), fg_color=COLORS["surface"],
                                  text_color=COLORS["text"], border_width=1, border_color=COLORS["border"],
                                  corner_radius=8, height=100)
        text_box.insert("1.0", initial)
        text_box.pack(fill="x", padx=18, pady=(0, 12))
        text_box.focus()

        result = [None]

        def on_ok():
            result[0] = text_box.get("1.0", "end").strip()
            dialog.destroy()

        def on_cancel():
            result[0] = None
            dialog.destroy()

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=18, pady=(0, 12))

        ctk.CTkButton(btn_frame, text="取消", width=90, height=34, command=on_cancel,
                     fg_color=COLORS["surface"], text_color=COLORS["text"], font=("微软雅黑", 11),
                     corner_radius=6).pack(side="left", padx=8, expand=True)

        ctk.CTkButton(btn_frame, text="确定", width=90, height=34, command=on_ok,
                     fg_color=COLORS["primary"], text_color="white", font=("微软雅黑", 11, "bold"),
                     corner_radius=6).pack(side="right", padx=8, expand=True)

        self.wait_window(dialog)
        return result[0]

    def add_todo(self):
        content = self.create_input_dialog("新增待办", "请输入待办内容：")
        if not content:
            return
        datetime_str = self.pick_datetime()
        if not datetime_str:
            return
        self.todo_list.append({
            "content": content,
            "deadline": datetime_str,
            "created_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        self.save_todos()
        self.refresh_list()
        messagebox.showinfo("成功", f"待办添加成功~{random.choice(MOTTO_LIST)}")

    def edit_todo(self):
        if self.todo_selected is None:
            messagebox.showwarning("提示", "请先点击选择要编辑的待办哦~")
            return
        todo = self.todo_list[self.todo_selected]
        content = self.create_input_dialog("编辑待办", "修改待办内容：", initial=todo["content"])
        if content is None or content == "":
            return
        datetime_str = self.pick_datetime()
        if not datetime_str:
            return
        self.todo_list[self.todo_selected]["content"] = content
        self.todo_list[self.todo_selected]["deadline"] = datetime_str
        self.save_todos()
        self.refresh_list()
        messagebox.showinfo("成功", "待办修改成功~")

    def delete_todo(self):
        if self.todo_selected is None:
            messagebox.showwarning("提示", "请先点击选择要完成的待办哦~")
            return
        todo = self.todo_list[self.todo_selected]
        self.done_list.insert(0, {
            "content": todo.get("content", ""),
            "deadline": todo.get("deadline", ""),
            "created_time": todo.get("created_time", ""),
            "completed_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        del self.todo_list[self.todo_selected]
        self.todo_selected = None
        self.save_todos()
        self.save_done_items()
        self.refresh_list()
        self.refresh_done_list()
        messagebox.showinfo("完成", f"太棒啦~ 已完成该任务！{random.choice(MOTTO_LIST)}")

    def delete_todo_perm(self):
        if self.todo_selected is None:
            messagebox.showwarning("提示", "请先点击选择要删除的待办哦~")
            return
        del self.todo_list[self.todo_selected]
        self.todo_selected = None
        self.save_todos()
        self.refresh_list()
        messagebox.showinfo("删除", "待办已删除")

    def show_reward_window(self):
        if self.reward_window is not None and self.reward_window.winfo_exists():
            self.reward_window.lift()
            self.reward_window.focus_force()
            return

        self.reward_window = ctk.CTkToplevel(self)
        self.reward_window.title("赞赏支持")
        self.reward_window.geometry("620x520")
        self.reward_window.minsize(560, 480)
        self.reward_window.configure(fg_color=COLORS["bg"])
        self.reward_window.attributes("-topmost", True)

        x = self.winfo_x() + max((self.winfo_width() - 620) // 2, 20)
        y = self.winfo_y() + max((self.winfo_height() - 520) // 2, 20)
        self.reward_window.geometry(f"620x520+{x}+{y}")

        header = ctk.CTkFrame(self.reward_window, fg_color=COLORS["surface"], height=58)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="赞赏支持", font=("微软雅黑", 17, "bold"),
                    text_color=COLORS["text"]).pack(side="left", padx=18)
        ctk.CTkLabel(header, text="感谢支持开发者继续完善蛋神工具箱",
                    font=("微软雅黑", 10), text_color=COLORS["text_secondary"]).pack(side="left", padx=8)

        content = ctk.CTkFrame(self.reward_window, fg_color=COLORS["bg"])
        content.pack(fill="both", expand=True, padx=16, pady=14)

        self.reward_images = []
        self._create_reward_card(content, "微信支付", WECHAT_REWARD_IMAGE, "#07C160").pack(
            side="left", fill="both", expand=True, padx=(0, 8)
        )
        self._create_reward_card(content, "支付宝", ALIPAY_REWARD_IMAGE, "#1677FF").pack(
            side="left", fill="both", expand=True, padx=(8, 0)
        )

        ctk.CTkButton(self.reward_window, text="关闭", width=96, height=32,
                     command=self.reward_window.destroy, fg_color=COLORS["surface"],
                     text_color=COLORS["text"], font=("微软雅黑", 11), corner_radius=5).pack(pady=(0, 14))

    def _create_reward_card(self, parent, title, image_path, accent_color):
        card = ctk.CTkFrame(parent, fg_color=COLORS["surface"], corner_radius=8,
                            border_width=1, border_color=COLORS["border"])
        ctk.CTkLabel(card, text=title, font=("微软雅黑", 14, "bold"),
                    text_color=accent_color).pack(pady=(12, 8))

        try:
            image = Image.open(image_path)
            image.thumbnail((236, 340), Image.LANCZOS)
            reward_image = ctk.CTkImage(light_image=image, dark_image=image, size=image.size)
            self.reward_images.append(reward_image)
            ctk.CTkLabel(card, text="", image=reward_image).pack(padx=12, pady=(0, 10))
        except Exception as e:
            ctk.CTkLabel(card, text=f"收款码加载失败\n{e}", font=("微软雅黑", 11),
                        text_color=COLORS["danger"]).pack(expand=True, padx=16, pady=30)

        ctk.CTkLabel(card, text="扫码支持开发者", font=("微软雅黑", 10),
                    text_color=COLORS["text_secondary"]).pack(pady=(0, 12))
        return card

    def show_done_window(self):
        if self.done_window is not None and self.done_window.winfo_exists():
            self.done_window.lift()
            self.done_window.focus_force()
            return

        self.done_selected = None
        self.done_window = ctk.CTkToplevel(self)
        self.done_window.title("已办列表")
        self.done_window.geometry("430x460")
        self.done_window.minsize(360, 360)
        self.done_window.configure(fg_color=COLORS["bg"])
        self.done_window.attributes("-topmost", True)

        x = self.winfo_x() + 30
        y = self.winfo_y() + 30
        self.done_window.geometry(f"430x460+{x}+{y}")

        header = ctk.CTkFrame(self.done_window, fg_color=COLORS["surface"], height=48)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="已办列表", font=("微软雅黑", 15, "bold"),
                    text_color=COLORS["text"]).pack(side="left", padx=16)

        action_frame = ctk.CTkFrame(self.done_window, fg_color=COLORS["bg"])
        action_frame.pack(fill="x", padx=14, pady=(10, 6))

        ctk.CTkButton(action_frame, text="＋ 添加", width=70, height=28, command=self.add_done_item,
                     fg_color=COLORS["primary"], text_color="white", font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(action_frame, text="编辑", width=56, height=28, command=self.edit_done_item,
                     fg_color=COLORS["surface"], text_color=COLORS["text"], font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)
        ctk.CTkButton(action_frame, text="删除", width=56, height=28, command=self.delete_done_item,
                     fg_color=COLORS["danger"], text_color="white", font=("微软雅黑", 10),
                     corner_radius=5).pack(side="left", padx=2)

        self.done_inner = ctk.CTkScrollableFrame(self.done_window, fg_color=COLORS["bg"],
                                                scrollbar_button_color=COLORS["surface"],
                                                scrollbar_button_hover_color=COLORS["surface_hover"])
        self.done_inner.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        self.refresh_done_list()

    def refresh_done_list(self):
        if self.done_inner is None or not self.done_inner.winfo_exists():
            return
        for widget in self.done_inner.winfo_children():
            widget.destroy()

        self.done_list = self.load_done_items()
        if self.done_selected is not None and self.done_selected >= len(self.done_list):
            self.done_selected = None

        if not self.done_list:
            ctk.CTkLabel(self.done_inner, text="还没有已完成的事情",
                        font=("微软雅黑", 12), text_color=COLORS["text_secondary"]).pack(pady=24)
            return

        for idx, item in enumerate(self.done_list):
            is_selected = idx == self.done_selected
            card = ctk.CTkFrame(self.done_inner, fg_color=COLORS["surface"], corner_radius=8,
                               border_width=2, border_color=COLORS["primary"] if is_selected else COLORS["border"])
            card.pack(fill="x", padx=4, pady=4, ipady=6)
            card.bind("<Button-1>", lambda e, i=idx: self.select_done_item(i))

            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=10)
            ctk.CTkButton(row, text="●" if is_selected else "○", width=24, height=24,
                         fg_color="transparent",
                         text_color=COLORS["primary"] if is_selected else COLORS["text_secondary"],
                         hover_color=COLORS["surface_hover"],
                         command=lambda i=idx: self.select_done_item(i)).pack(side="left", padx=(0, 8))

            text_frame = ctk.CTkFrame(row, fg_color="transparent")
            text_frame.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(text_frame, text=item.get("content", ""),
                        font=("微软雅黑", 12, "bold"), text_color=COLORS["text"],
                        anchor="w").pack(fill="x", anchor="w")
            ctk.CTkLabel(text_frame, text=f"完成于 {item.get('completed_time', '')}",
                        font=("微软雅黑", 9), text_color=COLORS["success"],
                        anchor="w").pack(fill="x", anchor="w", pady=(2, 0))

    def select_done_item(self, idx):
        self.done_selected = idx
        self.refresh_done_list()

    def add_done_item(self):
        content = self.create_input_dialog("添加已办", "请输入已完成事项：")
        if not content:
            return
        completed_time = self.create_input_dialog(
            "完成时间", "请输入完成时间：", initial=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        if not completed_time:
            return
        self.done_list.insert(0, {
            "content": content,
            "completed_time": completed_time,
            "created_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        self.save_done_items()
        self.refresh_done_list()
        self.update_work_stats()

    def edit_done_item(self):
        if self.done_selected is None:
            messagebox.showwarning("提示", "请先选择要编辑的已办事项")
            return
        item = self.done_list[self.done_selected]
        content = self.create_input_dialog("编辑已办", "修改已办内容：", initial=item.get("content", ""))
        if content is None or content == "":
            return
        completed_time = self.create_input_dialog(
            "完成时间", "修改完成时间：", initial=item.get("completed_time", "")
        )
        if not completed_time:
            return
        item["content"] = content
        item["completed_time"] = completed_time
        self.save_done_items()
        self.refresh_done_list()
        self.update_work_stats()

    def delete_done_item(self):
        if self.done_selected is None:
            messagebox.showwarning("提示", "请先选择要删除的已办事项")
            return
        del self.done_list[self.done_selected]
        self.done_selected = None
        self.save_done_items()
        self.refresh_done_list()
        self.update_work_stats()

    def add_phrase(self):
        text = self.create_input_dialog("添加话术", "请输入话术内容：")
        if text:
            self.phrases.append({"text": text})
            self.save_phrases()
            self.refresh_phrase_list()

    def edit_phrase(self, idx=None):
        if idx is None:
            if self.phrase_selected is not None:
                idx = self.phrase_selected
            else:
                messagebox.showwarning("提示", "请先点击选择要编辑的话术")
                return
        if 0 <= idx < len(self.phrases):
            new_text = self.create_input_dialog("编辑话术", "修改话术内容：",
                                               initial=self.phrases[idx]["text"])
            if new_text:
                self.phrases[idx]["text"] = new_text
                self.save_phrases()
                self.refresh_phrase_list()

    def delete_phrase(self):
        if self.phrase_selected is not None:
            idx = self.phrase_selected
            del self.phrases[idx]
            self.save_phrases()
            self.phrase_selected = None
            self.refresh_phrase_list()
        else:
            messagebox.showwarning("提示", "请先点击选择要删除的话术")

    def check_reminders(self):
        reminded = set()  # 记录已提醒的待办
        while self.is_running:
            try:
                now = datetime.now()
                reminders = []
                for idx, todo in enumerate(self.todo_list):
                    try:
                        deadline = datetime.strptime(todo["deadline"], "%Y-%m-%d %H:%M")
                        diff_seconds = (deadline - now).total_seconds()
                        # 只提醒即将到期（5分钟内）且未过期的待办，且只提醒一次
                        if 0 <= diff_seconds / 60 <= REMINDER_MINUTES and idx not in reminded:
                            reminders.append(todo)
                            reminded.add(idx)
                    except:
                        continue
                if reminders:
                    text = "待办提醒~\n\n"
                    for i, t in enumerate(reminders, 1):
                        text += f"{i}. {t['content']}\n   截止：{t['deadline']}\n\n"
                    self.after(0, lambda: messagebox.showwarning("待办提醒", text))
            except:
                pass
            time.sleep(60)

    def start_reminder_check(self):
        t = threading.Thread(target=self.check_reminders, daemon=True)
        t.start()

    def on_close(self):
        self.is_running = False
        if hasattr(self, "snake_game"):
            self.snake_game.stop_all_jobs()
        self.save_window_config()
        self.destroy()

if __name__ == "__main__":
    try:
        root = App()
        root.protocol("WM_DELETE_WINDOW", root.on_close)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("启动失败", f"程序启动失败：{str(e)}")
