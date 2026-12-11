"""
GIRL EATING LAVA — Android Edition
Built with Kivy. Touch the on-screen arrows to move.
Collect glowing lava orbs, avoid falling rocks, and survive as long as you can.
"""

import json
import math
import os
import random
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Rectangle, Line, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.utils import get_color_from_hex

BG = get_color_from_hex("#100914")
PURPLE = get_color_from_hex("#27102C")
PINK = get_color_from_hex("#FF79B7")
HOT_PINK = get_color_from_hex("#FF3E91")
ORANGE = get_color_from_hex("#FF8A22")
YELLOW = get_color_from_hex("#FFD84D")
RED = get_color_from_hex("#F04438")
WHITE = get_color_from_hex("#FFF4FA")
MUTED = get_color_from_hex("#D4B7CC")
GREEN = get_color_from_hex("#69E6A6")


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


class GameWorld(Widget):
    def __init__(self, on_game_over, **kwargs):
        super().__init__(**kwargs)
        self.on_game_over = on_game_over
        self.score = 0
        self.lives = 3
        self.level = 1
        self.elapsed = 0.0
        self.player_x = 0.0
        self.player_y = 0.0
        self.player_w = dp(42)
        self.player_h = dp(58)
        self.orb = None
        self.rocks = []
        self.particles = []
        self.move_x = 0
        self.move_y = 0
        self.invulnerable = 0
        self.game_running = False
        self.best = 0
        self._load_best()
        self.bind(size=self._layout, pos=self._layout)
        Clock.schedule_interval(self.update, 1 / 60)

    def _load_best(self):
        try:
            path = os.path.join(App.get_running_app().user_data_dir, "best_score.json")
            with open(path, "r", encoding="utf-8") as f:
                self.best = int(json.load(f).get("best", 0))
        except Exception:
            self.best = 0

    def _save_best(self):
        try:
            path = os.path.join(App.get_running_app().user_data_dir, "best_score.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"best": self.best}, f)
        except Exception:
            pass

    def start(self):
        self.score = 0
        self.lives = 3
        self.level = 1
        self.elapsed = 0
        self.rocks = []
        self.particles = []
        self.invulnerable = 1.5
        self.player_x = self.x + self.width * 0.5
        self.player_y = self.y + self.height * 0.22
        self._spawn_orb()
        self.game_running = True
        self.draw()

    def _layout(self, *_):
        if self.width <= 0 or self.height <= 0:
            return
        if self.player_x == 0:
            self.player_x = self.center_x
            self.player_y = self.y + self.height * 0.22
        if self.orb is None:
            self._spawn_orb()
        self.draw()

    def _spawn_orb(self):
        margin = dp(28)
        self.orb = [
            random.uniform(self.x + margin, self.right - margin),
            random.uniform(self.y + self.height * 0.32, self.top - dp(90)),
            random.uniform(0, math.tau),
        ]

    def _spawn_rock(self):
        size = random.uniform(dp(22), dp(38))
        self.rocks.append([
            random.uniform(self.x + size, self.right - size),
            self.top + size,
            size,
            random.uniform(dp(150), dp(230)) * (1 + self.level * 0.13),
            random.uniform(-1.0, 1.0),
        ])

    def set_move(self, dx, dy):
        self.move_x = dx
        self.move_y = dy

    def stop_move(self):
        self.move_x = 0
        self.move_y = 0

    def update(self, dt):
        if not self.game_running or self.width <= 0 or self.height <= 0:
            return
        dt = min(dt, 0.04)
        self.elapsed += dt
        self.level = 1 + self.score // 8
        self.invulnerable = max(0, self.invulnerable - dt)

        speed = dp(245) + self.level * dp(8)
        self.player_x += self.move_x * speed * dt
        self.player_y += self.move_y * speed * dt
        halfw = self.player_w / 2
        self.player_x = clamp(self.player_x, self.x + halfw, self.right - halfw)
        self.player_y = clamp(self.player_y, self.y + self.player_h / 2, self.top - self.player_h / 2)

        if random.random() < (0.45 + self.level * 0.045) * dt:
            self._spawn_rock()

        # Collect glowing lava orb.
        if self.orb:
            ox, oy, phase = self.orb
            if math.hypot(self.player_x - ox, self.player_y - oy) < dp(42):
                self.score += 1
                self._burst(ox, oy, ORANGE)
                self._spawn_orb()

        # Falling rocks.
        kept = []
        for rock in self.rocks:
            rx, ry, size, fall_speed, drift = rock
            ry -= fall_speed * dt
            rx += math.sin(self.elapsed * 2 + drift) * dp(22) * dt
            if ry < self.y - size:
                continue
            if self.invulnerable <= 0 and math.hypot(self.player_x - rx, self.player_y - ry) < (size * 0.55 + dp(23)):
                self.lives -= 1
                self.invulnerable = 1.25
                self._burst(self.player_x, self.player_y, HOT_PINK)
                continue
            kept.append([rx, ry, size, fall_speed, drift])
        self.rocks = kept

        # Particle effects.
        p_kept = []
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[4] -= dt
            if p[4] > 0:
                p_kept.append(p)
        self.particles = p_kept

        if self.score > self.best:
            self.best = self.score
            self._save_best()
        if self.lives <= 0:
            self.game_running = False
            self.on_game_over(self.score, self.best)
        self.draw()

    def _burst(self, x, y, color):
        for _ in range(12):
            angle = random.random() * math.tau
            speed = random.uniform(dp(35), dp(120))
            self.particles.append([x, y, math.cos(angle) * speed,
                                   math.sin(angle) * speed, 0.45, color])

    def draw(self):
        self.canvas.clear()
        with self.canvas:
            # Background.
            Color(*BG)
            Rectangle(pos=self.pos, size=self.size)

            # Distant glowing volcanoes / horizon.
            Color(*PURPLE)
            Rectangle(pos=(self.x, self.y), size=(self.width, self.height * 0.16))
            for i in range(5):
                vx = self.x + self.width * (i / 4)
                Color(0.40, 0.08, 0.12, 0.22)
                Ellipse(pos=(vx - dp(65), self.y + self.height * 0.08),
                        size=(dp(150), dp(95)))

            # Floating embers.
            for i in range(22):
                px = self.x + ((i * 79 + self.elapsed * (12 + i % 5) * 3) % max(1, self.width))
                py = self.y + ((i * 43 + self.elapsed * (18 + i % 4) * 2) % max(1, self.height))
                Color(1, 0.35 + (i % 3) * 0.12, 0.08, 0.32)
                Ellipse(pos=(px, py), size=(dp(2 + i % 3), dp(2 + i % 3)))

            # Lava orb.
            if self.orb:
                ox, oy, phase = self.orb
                pulse = 1 + 0.12 * math.sin(self.elapsed * 6 + phase)
                r = dp(16) * pulse
                Color(1, 0.30, 0.04, 0.18)
                Ellipse(pos=(ox - r * 1.9, oy - r * 1.9), size=(r * 3.8, r * 3.8))
                Color(*ORANGE)
                Ellipse(pos=(ox - r, oy - r), size=(r * 2, r * 2))
                Color(*YELLOW)
                Ellipse(pos=(ox - r * .48, oy - r * .48), size=(r * .96, r * .96))
                Color(1, 1, 1, 0.9)
                Ellipse(pos=(ox - r * .22, oy + r * .10), size=(r * .35, r * .24))

            # Falling rocks.
            for rx, ry, size, speed, drift in self.rocks:
                Color(0.95, 0.22, 0.08, 0.22)
                Ellipse(pos=(rx - size * .8, ry - size * .8), size=(size * 1.6, size * 1.6))
                Color(0.35, 0.17, 0.17)
                Ellipse(pos=(rx - size / 2, ry - size / 2), size=(size, size))
                Color(0.95, 0.30, 0.10)
                Ellipse(pos=(rx - size * .22, ry + size * .05), size=(size * .35, size * .22))

            # Player character, blinking after hit.
            visible = self.invulnerable <= 0 or int(self.elapsed * 12) % 2 == 0
            if visible:
                px, py = self.player_x, self.player_y
                # Hair behind head.
                Color(0.22, 0.06, 0.15)
                Ellipse(pos=(px - dp(19), py + dp(2)), size=(dp(38), dp(44)))
                # Body / dress.
                Color(*HOT_PINK)
                Ellipse(pos=(px - dp(17), py - dp(31)), size=(dp(34), dp(38)))
                Color(1, 0.60, 0.78)
                Line(points=[px - dp(12), py - dp(7), px + dp(12), py - dp(7)], width=dp(2))
                # Face.
                Color(1, 0.78, 0.68)
                Ellipse(pos=(px - dp(14), py + dp(3)), size=(dp(28), dp(29)))
                # Hair cap and side locks.
                Color(0.22, 0.06, 0.15)
                Ellipse(pos=(px - dp(15), py + dp(19)), size=(dp(30), dp(16)))
                Ellipse(pos=(px - dp(17), py + dp(1)), size=(dp(9), dp(24)))
                Ellipse(pos=(px + dp(8), py + dp(1)), size=(dp(9), dp(24)))
                # Eyes.
                Color(0.12, 0.06, 0.10)
                Ellipse(pos=(px - dp(7), py + dp(13)), size=(dp(3), dp(4)))
                Ellipse(pos=(px + dp(4), py + dp(13)), size=(dp(3), dp(4)))
                # Smile.
                Color(0.75, 0.16, 0.25)
                Line(points=[px - dp(4), py + dp(8), px, py + dp(6), px + dp(4), py + dp(8)], width=dp(1.2))
                # Hair bow.
                Color(*PINK)
                Ellipse(pos=(px + dp(8), py + dp(27)), size=(dp(9), dp(7)))
                Ellipse(pos=(px + dp(14), py + dp(27)), size=(dp(9), dp(7)))

            # Particles.
            for px, py, vx, vy, life, color in self.particles:
                Color(color[0], color[1], color[2], min(1, life * 2))
                Ellipse(pos=(px - dp(3), py - dp(3)), size=(dp(6), dp(6)))


class TouchPad(Button):
    def __init__(self, direction, world, **kwargs):
        super().__init__(**kwargs)
        self.direction = direction
        self.world = world
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0.42, 0.08, 0.20, 0.92)
        self.color = WHITE
        self.font_size = "24sp"
        self.bold = True
        self.bind(on_press=self.press, on_release=self.release)

    def press(self, *_):
        self.world.set_move(*self.direction)

    def release(self, *_):
        self.world.stop_move()


class GameScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.root_layout = FloatLayout()
        self.world = GameWorld(self.game_over)
        self.root_layout.add_widget(self.world)

        self.hud = Label(text="", size_hint=(1, None), height=dp(46),
                         pos_hint={"top": 1}, color=WHITE,
                         font_size="17sp", bold=True)
        self.root_layout.add_widget(self.hud)

        # Touch controls: four large buttons for phones.
        pad = dp(58)
        self.root_layout.add_widget(TouchPad((-1, 0), self.world, text="◀",
            size_hint=(None, None), size=(pad, pad), pos_hint={"x": 0.04, "y": 0.04}))
        self.root_layout.add_widget(TouchPad((1, 0), self.world, text="▶",
            size_hint=(None, None), size=(pad, pad), pos_hint={"x": 0.20, "y": 0.04}))
        self.root_layout.add_widget(TouchPad((0, 1), self.world, text="▲",
            size_hint=(None, None), size=(pad, pad), pos_hint={"right": 0.96, "y": 0.15}))
        self.root_layout.add_widget(TouchPad((0, -1), self.world, text="▼",
            size_hint=(None, None), size=(pad, pad), pos_hint={"right": 0.96, "y": 0.04}))

        self.add_widget(self.root_layout)
        Clock.schedule_interval(self.refresh_hud, 0.1)

    def on_pre_enter(self, *_):
        self.world.start()

    def refresh_hud(self, *_):
        if self.manager and self.manager.current == "game":
            self.hud.text = f"  🌋 LAVA: {self.world.score}     ❤️ LIVES: {self.world.lives}     ⭐ LEVEL: {self.world.level}     BEST: {self.world.best}"

    def game_over(self, score, best):
        app = App.get_running_app()
        app.show_game_over(score, best)


class MenuScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        box = BoxLayout(orientation="vertical", padding=[dp(28), dp(35)],
                        spacing=dp(14))
        with box.canvas.before:
            Color(*BG)
            self.bg_rect = Rectangle(pos=box.pos, size=box.size)
        box.bind(pos=lambda obj, val: setattr(self.bg_rect, "pos", val),
                 size=lambda obj, val: setattr(self.bg_rect, "size", val))

        box.add_widget(Label(text="[b]GIRL EATING LAVA[/b]", markup=True,
                             font_size="32sp", color=HOT_PINK, size_hint_y=0.25))
        box.add_widget(Label(text="🌋  A fiery little survival adventure  🌋",
                             font_size="16sp", color=YELLOW, size_hint_y=0.12))
        box.add_widget(Label(text="Collect glowing lava orbs to score points.\nDodge the falling hot rocks!\nYou have 3 lives. How long can you last?",
                             font_size="17sp", color=WHITE, halign="center",
                             valign="middle", size_hint_y=0.28))
        start = Button(text="PLAY GAME", size_hint=(1, None), height=dp(60),
                       background_normal="", background_color=HOT_PINK,
                       color=WHITE, bold=True, font_size="20sp")
        start.bind(on_release=lambda *_: setattr(self.manager, "current", "game"))
        box.add_widget(start)
        box.add_widget(Label(text="MOVE: use the four touch buttons\nBest score is saved on this device.",
                             font_size="14sp", color=MUTED, size_hint_y=0.18))
        self.add_widget(box)


class GameOverScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.box = BoxLayout(orientation="vertical", padding=dp(32), spacing=dp(18))
        with self.box.canvas.before:
            Color(*BG)
            self.bg_rect = Rectangle(pos=self.box.pos, size=self.box.size)
        self.box.bind(pos=lambda obj, val: setattr(self.bg_rect, "pos", val),
                      size=lambda obj, val: setattr(self.bg_rect, "size", val))
        self.title = Label(text="[b]GAME OVER![/b]", markup=True, font_size="34sp",
                           color=RED, size_hint_y=0.28)
        self.stats = Label(text="", font_size="20sp", color=WHITE)
        again = Button(text="PLAY AGAIN", size_hint=(1, None), height=dp(60),
                       background_normal="", background_color=HOT_PINK,
                       color=WHITE, bold=True, font_size="20sp")
        again.bind(on_release=lambda *_: setattr(self.manager, "current", "game"))
        menu = Button(text="MAIN MENU", size_hint=(1, None), height=dp(52),
                      background_normal="", background_color=(0.28, 0.12, 0.30, 1),
                      color=WHITE)
        menu.bind(on_release=lambda *_: setattr(self.manager, "current", "menu"))
        self.box.add_widget(self.title)
        self.box.add_widget(self.stats)
        self.box.add_widget(again)
        self.box.add_widget(menu)
        self.add_widget(self.box)

    def set_stats(self, score, best):
        self.stats.text = f"Your score: {score}\nBest score: {best}\n\nThe lava cave awaits!"


class LavaApp(App):
    title = "Girl Eating Lava"

    def build(self):
        Window.clearcolor = BG
        sm = ScreenManager()
        sm.add_widget(MenuScreen(name="menu"))
        sm.add_widget(GameScreen(name="game"))
        sm.add_widget(GameOverScreen(name="over"))
        return sm

    def show_game_over(self, score, best):
        over = self.root.get_screen("over")
        over.set_stats(score, best)
        self.root.current = "over"


if __name__ == "__main__":
    LavaApp().run()
