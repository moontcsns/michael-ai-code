import tkinter as tk
import random
import time


WIDTH = 800
HEIGHT = 400
GROUND_Y = 340
PLAYER_SIZE = 30
GRAVITY = 0.8
JUMP_VELOCITY = -13
BASE_BRICK_SPEED = 7
SPAWN_EVERY_MS = 1400
FRAME_MS = 20
COIN_EVERY_MS = 2100
SHIELD_EVERY_MS = 6200
MAX_JUMPS = 2
DASH_MS = 220
DASH_COOLDOWN_MS = 900
PARTICLE_LIFE_MS = 420
BARRIER_EVERY_MS = 3200


class JumpGame:
    def __init__(self, root, on_exit=None):
        self.root = root
        self.root.title("Jump Over Kill Bricks")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack()

        # Back to menu button (appears below the canvas)
        self.on_exit = on_exit
        self.back_btn = tk.Button(root, text="Back to Menu", command=self.on_back)
        self.back_btn.pack(side="bottom", pady=6)

        self.stars = []
        for _ in range(26):
            x = random.randint(0, WIDTH)
            y = random.randint(20, 180)
            size = random.randint(1, 3)
            star = self.canvas.create_oval(x, y, x + size, y + size, fill="#d9f0ff", outline="")
            self.stars.append({"id": star, "x": x, "y": y, "size": size, "speed": random.uniform(0.2, 0.6)})

        self.player = self.canvas.create_rectangle(80, GROUND_Y - PLAYER_SIZE, 80 + PLAYER_SIZE, GROUND_Y, fill="#4cc9f0", outline="")
        self.shield_ring = self.canvas.create_oval(76, GROUND_Y - PLAYER_SIZE - 4, 114, GROUND_Y + 4, outline="", width=2)
        self.ground = self.canvas.create_rectangle(0, GROUND_Y, WIDTH, HEIGHT, fill="#2d6a4f", outline="")
        self.ground_line = self.canvas.create_rectangle(0, GROUND_Y - 6, WIDTH, GROUND_Y, fill="#3a7d58", outline="")
        self.score_text = self.canvas.create_text(12, 12, anchor="nw", fill="white", font=("Arial", 16, "bold"), text="Score: 0")
        self.best_text = self.canvas.create_text(12, 34, anchor="nw", fill="#c8d6e5", font=("Arial", 11, "bold"), text="Best: 0")
        self.shield_text = self.canvas.create_text(12, 52, anchor="nw", fill="#ffd166", font=("Arial", 11, "bold"), text="Shield: 0")
        self.level_text = self.canvas.create_text(12, 70, anchor="nw", fill="#b8f2e6", font=("Arial", 11, "bold"), text="Level: 1")
        self.message_text = self.canvas.create_text(
            WIDTH // 2,
            HEIGHT // 2,
            fill="white",
            font=("Arial", 18, "bold"),
            text="Press Space to jump",
        )

        self.player_y = GROUND_Y - PLAYER_SIZE
        self.player_vy = 0
        self.on_ground = True
        self.jump_count = 0
        self.bricks = []
        self.coins = []
        self.shields = []
        self.barriers = []
        self.score = 0
        self.best_score = 0
        self.shield_charges = 0
        self.level = 1
        self.dash_active = False
        self.dash_until = 0
        self.dash_ready_at = 0
        self.game_over = False
        self.started = False
        self.scroll = 0
        self.particles = []
        self.flash = 0

        self.root.bind("<space>", self.jump)
        self.root.bind("<KeyPress-r>", self.restart)
        self.root.bind("<Button-1>", self.jump)
        self.root.bind("<Shift_L>", self.dash)
        self.root.bind("<Shift_R>", self.dash)

        self.root.after(FRAME_MS, self.update)
        self.root.after(SPAWN_EVERY_MS, self.spawn_brick)
        self.root.after(COIN_EVERY_MS, self.spawn_coin)
        self.root.after(SHIELD_EVERY_MS, self.spawn_shield)
        self.root.after(BARRIER_EVERY_MS, self.spawn_barrier)

    def now_ms(self):
        return int(time.monotonic() * 1000)

    def clear_hazards(self):
        for brick in self.bricks:
            self.canvas.delete(brick["id"])
        for coin in self.coins:
            self.canvas.delete(coin["id"])
        for shield in self.shields:
            self.canvas.delete(shield["id"])
        for barrier in self.barriers:
            self.canvas.delete(barrier["id"])
            self.canvas.delete(barrier["label_id"])
        self.bricks.clear()
        self.coins.clear()
        self.shields.clear()
        self.barriers.clear()

    def jump(self, event=None):
        if self.game_over:
            self.restart()
            return
        if not self.started:
            self.started = True
            self.canvas.itemconfigure(self.message_text, text="")
        if self.on_ground or self.jump_count < MAX_JUMPS:
            self.player_vy = JUMP_VELOCITY
            self.on_ground = False
            self.jump_count += 1
            self.burst_particles(6, "#4cc9f0")

    def dash(self, event=None):
        if self.game_over or not self.started:
            return
        if self.dash_active:
            return
        now = self.now_ms()
        if self.dash_ready_at and now < self.dash_ready_at:
            return
        self.dash_active = True
        self.dash_until = now + DASH_MS
        self.dash_ready_at = self.dash_until + DASH_COOLDOWN_MS
        self.player_vy = min(self.player_vy, -2)
        self.burst_particles(10, "#90e0ef")

    def burst_particles(self, count, color):
        x1, y1, x2, y2 = self.canvas.coords(self.player)
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2
        for _ in range(count):
            size = random.randint(2, 4)
            dx = random.uniform(-3.5, 3.5)
            dy = random.uniform(-3.5, 3.5)
            particle = self.canvas.create_oval(cx, cy, cx + size, cy + size, fill=color, outline="")
            self.particles.append(
                {
                    "id": particle,
                    "x": cx,
                    "y": cy,
                    "dx": dx,
                    "dy": dy,
                    "size": size,
                    "born": self.now_ms(),
                }
            )

    def restart(self, event=None):
        self.clear_hazards()
        for particle in self.particles:
            self.canvas.delete(particle["id"])
        self.bricks.clear()
        self.coins.clear()
        self.shields.clear()
        self.barriers.clear()
        self.particles.clear()
        self.score = 0
        self.player_y = GROUND_Y - PLAYER_SIZE
        self.player_vy = 0
        self.on_ground = True
        self.jump_count = 0
        self.scroll = 0
        self.shield_charges = 0
        self.level = 1
        self.dash_active = False
        self.dash_until = 0
        self.dash_ready_at = 0
        self.flash = 0
        self.game_over = False
        self.started = False
        self.canvas.coords(self.player, 80, self.player_y, 80 + PLAYER_SIZE, self.player_y + PLAYER_SIZE)
        self.canvas.coords(self.shield_ring, 76, self.player_y - 4, 114, self.player_y + PLAYER_SIZE + 4)
        self.canvas.itemconfigure(self.score_text, text="Score: 0")
        self.canvas.itemconfigure(self.best_text, text=f"Best: {self.best_score}")
        self.canvas.itemconfigure(self.shield_text, text="Shield: 0")
        self.canvas.itemconfigure(self.level_text, text="Level: 1")
        self.canvas.itemconfigure(self.message_text, text="Press Space to jump")
        self.canvas.itemconfigure(self.shield_ring, outline="", width=2)
        self.canvas.configure(bg="#1e1e1e")

    def on_back(self):
        # Cleanly stop the game loop and return to menu if provided
        self._exiting = True
        self.game_over = True
        try:
            self.clear_hazards()
        except Exception:
            pass
        for particle in list(self.particles):
            try:
                self.canvas.delete(particle["id"])
            except Exception:
                pass
        try:
            # destroy the canvas and UI widgets
            self.canvas.destroy()
        except Exception:
            pass
        try:
            self.back_btn.destroy()
        except Exception:
            pass
        # If an on_exit callback exists, call it to show the menu
        if self.on_exit:
            self.on_exit()

    def spawn_brick(self):
        if not self.game_over:
            height = random.randint(25, 55)
            width = random.choice([24, 30, 36])
            x = WIDTH + 10
            y = GROUND_Y - height
            brick_id = self.canvas.create_rectangle(x, y, x + width, GROUND_Y, fill="#e63946", outline="")
            self.bricks.append({"id": brick_id, "x": x, "y": y, "w": width, "h": height})

            if random.random() < 0.35:
                top_height = random.randint(18, 30)
                top_y = GROUND_Y - height - 54
                top_id = self.canvas.create_rectangle(x + 46, top_y, x + 46 + 28, top_y + top_height, fill="#ff7b00", outline="")
                self.bricks.append({"id": top_id, "x": x + 46, "y": top_y, "w": 28, "h": top_height})
        delay = max(700, SPAWN_EVERY_MS - (self.level - 1) * 90)
        self.root.after(delay, self.spawn_brick)

    def spawn_coin(self):
        if not self.game_over and self.started:
            y = random.randint(GROUND_Y - 150, GROUND_Y - 70)
            coin_id = self.canvas.create_oval(WIDTH + 10, y, WIDTH + 26, y + 16, fill="#ffd166", outline="")
            self.coins.append({"id": coin_id, "x": WIDTH + 10, "y": y, "w": 16, "h": 16})
        self.root.after(max(1200, COIN_EVERY_MS - (self.level - 1) * 100), self.spawn_coin)

    def spawn_shield(self):
        if not self.game_over and self.started and self.shield_charges == 0:
            y = random.randint(GROUND_Y - 120, GROUND_Y - 60)
            shield_id = self.canvas.create_oval(WIDTH + 10, y, WIDTH + 30, y + 20, fill="#90e0ef", outline="")
            self.shields.append({"id": shield_id, "x": WIDTH + 10, "y": y, "w": 20, "h": 20})
        self.root.after(SHIELD_EVERY_MS, self.spawn_shield)

    def spawn_barrier(self):
        if not self.game_over and self.started:
            width = random.randint(40, 54)
            height = random.randint(58, 92)
            x = WIDTH + random.randint(20, 90)
            required = random.randint(8, 18) + self.level
            y = GROUND_Y - height
            color = "#7b2cbf" if required < 16 else "#d00000"
            barrier_id = self.canvas.create_rectangle(x, y, x + width, GROUND_Y, fill=color, outline="")
            label_id = self.canvas.create_text(
                x + width / 2,
                y + height / 2,
                text=str(required),
                fill="white",
                font=("Arial", 14, "bold"),
            )
            self.barriers.append(
                {
                    "id": barrier_id,
                    "label_id": label_id,
                    "x": x,
                    "y": y,
                    "w": width,
                    "h": height,
                    "required": required,
                }
            )
        delay = max(1700, BARRIER_EVERY_MS - (self.level - 1) * 120)
        self.root.after(delay, self.spawn_barrier)

    def collides(self, px1, py1, px2, py2, brick):
        bx1 = brick["x"]
        by1 = brick["y"]
        bx2 = bx1 + brick["w"]
        by2 = by1 + brick["h"]
        return not (px2 <= bx1 or px1 >= bx2 or py2 <= by1 or py1 >= by2)

    def collect(self, px1, py1, px2, py2, item):
        ix1 = item["x"]
        iy1 = item["y"]
        ix2 = ix1 + item["w"]
        iy2 = iy1 + item["h"]
        return not (px2 <= ix1 or px1 >= ix2 or py2 <= iy1 or py1 >= iy2)

    def pop_particle(self, x, y, color, dx=None, dy=None, size=None):
        size = size if size is not None else random.randint(2, 5)
        dx = dx if dx is not None else random.uniform(-2.8, 2.8)
        dy = dy if dy is not None else random.uniform(-3.2, 2.0)
        particle = self.canvas.create_oval(x, y, x + size, y + size, fill=color, outline="")
        self.particles.append(
            {
                "id": particle,
                "x": x,
                "y": y,
                "dx": dx,
                "dy": dy,
                "size": size,
                "born": self.now_ms(),
            }
        )

    def update_level(self):
        new_level = 1 + self.score // 12
        if new_level != self.level:
            self.level = new_level
            self.flash = 5
        self.canvas.itemconfigure(self.level_text, text=f"Level: {self.level}")

    def update(self):
        if not self.game_over:
            now = self.now_ms()
            if self.dash_active and now >= self.dash_until:
                self.dash_active = False

            self.player_vy += GRAVITY
            self.player_y += self.player_vy
            speed = BASE_BRICK_SPEED + min(self.score // 8, 6) + (2 if self.dash_active else 0)
            self.scroll = (self.scroll + speed * 0.4) % 32

            if self.player_y >= GROUND_Y - PLAYER_SIZE:
                self.player_y = GROUND_Y - PLAYER_SIZE
                self.player_vy = 0
                self.on_ground = True
                self.jump_count = 0
            else:
                self.on_ground = False

            px1 = 80
            py1 = self.player_y
            px2 = px1 + PLAYER_SIZE
            py2 = py1 + PLAYER_SIZE
            self.canvas.coords(self.player, px1, py1, px2, py2)
            self.canvas.coords(self.shield_ring, px1 - 4, py1 - 4, px2 + 4, py2 + 4)
            self.canvas.itemconfigure(self.shield_ring, outline="#90e0ef" if self.shield_charges > 0 else "")
            self.canvas.itemconfigure(self.player, fill="#72efdd" if self.dash_active else "#4cc9f0")
            if self.flash:
                self.canvas.configure(bg="#2a1d1d" if self.flash % 2 else "#1e1e1e")
                self.flash -= 1
            else:
                self.canvas.configure(bg="#1e1e1e")

            for star in self.stars:
                star["x"] -= star["speed"]
                if star["x"] < -star["size"]:
                    star["x"] = WIDTH + star["size"]
                    star["y"] = random.randint(20, 180)
                self.canvas.coords(star["id"], star["x"], star["y"], star["x"] + star["size"], star["y"] + star["size"])

            self.canvas.coords(self.ground_line, -self.scroll, GROUND_Y - 6, WIDTH, GROUND_Y)

            remaining = []
            for brick in self.bricks:
                brick["x"] -= speed
                self.canvas.coords(
                    brick["id"],
                    brick["x"],
                    brick["y"],
                    brick["x"] + brick["w"],
                    brick["y"] + brick["h"],
                )
                if brick["x"] + brick["w"] > 0:
                    if self.collides(px1, py1, px2, py2, brick):
                        if self.shield_charges > 0:
                            self.shield_charges -= 1
                            self.canvas.delete(brick["id"])
                            self.burst_particles(12, "#90e0ef")
                            continue
                        self.game_over = True
                        self.best_score = max(self.best_score, self.score)
                        self.canvas.itemconfigure(self.message_text, text="Game Over - Press R or Space")
                        self.burst_particles(14, "#ff6b6b")
                        self.clear_hazards()
                        remaining = []
                        break
                    else:
                        remaining.append(brick)
                else:
                    self.canvas.delete(brick["id"])
                    self.score += 1
                    self.burst_particles(3, "#ff7b00")

            self.bricks = remaining

            remaining_coins = []
            for coin in self.coins:
                coin["x"] -= speed + 1
                self.canvas.coords(coin["id"], coin["x"], coin["y"], coin["x"] + coin["w"], coin["y"] + coin["h"])
                if coin["x"] + coin["w"] > 0:
                    if self.collect(px1, py1, px2, py2, coin):
                        self.canvas.delete(coin["id"])
                        self.score += 3
                        self.shield_charges = min(2, self.shield_charges + 1)
                        self.burst_particles(8, "#ffd166")
                    else:
                        remaining_coins.append(coin)
                else:
                    self.canvas.delete(coin["id"])
            self.coins = remaining_coins

            remaining_shields = []
            for shield in self.shields:
                shield["x"] -= speed
                self.canvas.coords(
                    shield["id"],
                    shield["x"],
                    shield["y"],
                    shield["x"] + shield["w"],
                    shield["y"] + shield["h"],
                )
                if shield["x"] + shield["w"] > 0:
                    if self.collect(px1, py1, px2, py2, shield):
                        self.canvas.delete(shield["id"])
                        self.shield_charges = 1
                        self.burst_particles(10, "#90e0ef")
                    else:
                        remaining_shields.append(shield)
                else:
                    self.canvas.delete(shield["id"])
            self.shields = remaining_shields

            remaining_barriers = []
            for barrier in self.barriers:
                barrier["x"] -= speed
                self.canvas.coords(
                    barrier["id"],
                    barrier["x"],
                    barrier["y"],
                    barrier["x"] + barrier["w"],
                    barrier["y"] + barrier["h"],
                )
                self.canvas.coords(
                    barrier["label_id"],
                    barrier["x"] + barrier["w"] / 2,
                    barrier["y"] + barrier["h"] / 2,
                )
                if barrier["x"] + barrier["w"] > 0:
                    if self.collides(px1, py1, px2, py2, barrier):
                        if self.score >= barrier["required"]:
                            self.score += 2
                            self.burst_particles(12, "#b8f2e6")
                            self.canvas.delete(barrier["id"])
                            self.canvas.delete(barrier["label_id"])
                        else:
                            self.game_over = True
                            self.best_score = max(self.best_score, self.score)
                            self.canvas.itemconfigure(
                                self.message_text,
                                text=f"Need {barrier['required']} score to pass - Press R or Space",
                            )
                            self.burst_particles(14, "#ff6b6b")
                            self.clear_hazards()
                            remaining_barriers = []
                            break
                    else:
                        remaining_barriers.append(barrier)
                else:
                    self.canvas.delete(barrier["id"])
                    self.canvas.delete(barrier["label_id"])
            self.barriers = remaining_barriers

            remaining_particles = []
            for particle in self.particles:
                particle["x"] += particle["dx"]
                particle["y"] += particle["dy"]
                particle["dy"] += 0.12
                self.canvas.coords(
                    particle["id"],
                    particle["x"],
                    particle["y"],
                    particle["x"] + particle["size"],
                    particle["y"] + particle["size"],
                )
                if now - particle["born"] < PARTICLE_LIFE_MS and -20 < particle["x"] < WIDTH + 20 and -20 < particle["y"] < HEIGHT + 20:
                    remaining_particles.append(particle)
                else:
                    self.canvas.delete(particle["id"])
            self.particles = remaining_particles

            self.update_level()
            self.canvas.itemconfigure(self.score_text, text=f"Score: {self.score}")
            self.canvas.itemconfigure(self.best_text, text=f"Best: {max(self.best_score, self.score)}")
            self.canvas.itemconfigure(self.shield_text, text=f"Shield: {self.shield_charges}")

        self.root.after(FRAME_MS, self.update)


def show_menu(root):
    # Simple menu to pick a game
    menu_frame = tk.Frame(root, bg="#111111")
    menu_frame.pack(fill="both", expand=True)

    title = tk.Label(menu_frame, text="Select a Game", fg="white", bg="#111111", font=("Arial", 22, "bold"))
    title.pack(pady=18)

    def start_jump():
        menu_frame.destroy()
        JumpGame(root, on_exit=lambda: show_menu(root))

    def start_israel_quiz():
        menu_frame.destroy()
        IsraelQuizGame(root, on_exit=lambda: show_menu(root))

    btn1 = tk.Button(menu_frame, text="Jump Game", width=20, command=start_jump)
    btn1.pack(pady=8)
    btn2 = tk.Button(menu_frame, text="Israel Quiz", width=20, command=start_israel_quiz)
    btn2.pack(pady=8)


class IsraelQuizGame:
    def __init__(self, root, on_exit=None):
        self.root = root
        self.on_exit = on_exit
        self.frame = tk.Frame(root, bg="#1e1e1e")
        self.frame.pack(fill="both", expand=True)
        self.title = tk.Label(self.frame, text="Israel Quiz", fg="#ffd166", bg="#1e1e1e", font=("Arial", 20, "bold"))
        self.title.pack(pady=12)

        # Non-controversial, factual questions
        self.questions = [
            {"q": "What is the capital of Israel?", "choices": ["Tel Aviv", "Haifa", "Jerusalem", "Beersheba"], "a": 2},
            {"q": "Official primary language in Israel?", "choices": ["Hebrew", "Arabic", "English", "Amharic"], "a": 0},
            {"q": "What is the currency of Israel?", "choices": ["Dollar", "Euro", "Shekel", "Pound"], "a": 2},
            {"q": "What are the main colors of the Israeli flag?", "choices": ["Blue & White", "Green & White", "Red & White", "Black & Gold"], "a": 0},
            {"q": "Which bird is Israel's national bird?", "choices": ["Sparrow", "Hoopoe", "Eagle", "Dove"], "a": 1},
        ]
        self.index = 0
        self.score = 0

        self.q_label = tk.Label(self.frame, text="", fg="white", bg="#1e1e1e", font=("Arial", 16), wraplength=680, justify="left")
        self.q_label.pack(pady=8)
        self.choice_buttons = []
        for i in range(4):
            b = tk.Button(self.frame, text="", width=40, command=lambda i=i: self.choose(i))
            b.pack(pady=4)
            self.choice_buttons.append(b)

        self.feedback = tk.Label(self.frame, text="", fg="#ffd166", bg="#1e1e1e", font=("Arial", 12))
        self.feedback.pack(pady=6)

        self.next_btn = tk.Button(self.frame, text="Next", command=self.next_q, state="disabled")
        self.next_btn.pack(pady=4)

        self.back_btn = tk.Button(self.frame, text="Back to Menu", command=self.on_back)
        self.back_btn.pack(side="bottom", pady=6)

        self.show_question()

    def show_question(self):
        q = self.questions[self.index]
        self.q_label.config(text=f"Q{self.index+1}: {q['q']}")
        for i, choice in enumerate(q["choices"]):
            self.choice_buttons[i].config(text=choice, state="normal", bg="#f0f0f0")
        self.feedback.config(text="")
        self.next_btn.config(state="disabled")

    def choose(self, i):
        q = self.questions[self.index]
        for btn in self.choice_buttons:
            btn.config(state="disabled")
        if i == q["a"]:
            self.score += 1
            self.feedback.config(text="Correct!", fg="#90e0ef")
        else:
            correct = q["choices"][q["a"]]
            self.feedback.config(text=f"Wrong. Correct: {correct}", fg="#ff6b6b")
        self.next_btn.config(state="normal")

    def next_q(self):
        self.index += 1
        if self.index >= len(self.questions):
            self.show_result()
        else:
            self.show_question()

    def show_result(self):
        for w in self.frame.winfo_children():
            w.destroy()
        result = tk.Label(self.frame, text=f"Quiz Complete! Score: {self.score}/{len(self.questions)}", fg="white", bg="#1e1e1e", font=("Arial", 16))
        result.pack(pady=18)
        back = tk.Button(self.frame, text="Back to Menu", command=self.on_back)
        back.pack(pady=6)

    def on_back(self):
        try:
            self.frame.destroy()
        except Exception:
            pass
        if self.on_exit:
            self.on_exit()


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Games Menu")
    root.resizable(False, False)
    show_menu(root)
    root.mainloop()
