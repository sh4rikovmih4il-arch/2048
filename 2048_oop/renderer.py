import turtle


class GameRenderer:
    TILE_COLORS = {
        2: "#EEE4DA", 4: "#EDE0C8", 8: "#F2B179", 16: "#F59563",
        32: "#F67C5F", 64: "#F84028", 128: "#EDCF72", 256: "#EDCC61",
        512: "#EDC850", 1024: "#EDC53F", 2048: "#EDC22E"
    }

    def __init__(self, game, cell_size=100):
        self.game = game
        self.cell = cell_size
        # Автоматически центрируем поле любого размера (4x4, 5x5 и т.д.)
        self.offset = -(self.game.size * self.cell) / 2
        self.is_finished = False

        self.screen = turtle.Screen()
        self.screen.title("2048")
        self.screen.bgcolor("#FAF8EF")

        self.t = turtle.Turtle()
        self.t.hideturtle()
        self.t.speed(0)
        turtle.tracer(0)

    def _draw_grid(self):
        self.t.color("#6B635A")
        self.t.pensize(5)
        board_px = self.game.size * self.cell

        for i in range(self.game.size + 1):
            x = self.offset + i * self.cell
            self.t.penup()
            self.t.goto(x, self.offset)
            self.t.setheading(90)
            self.t.pendown()
            self.t.forward(board_px)

        for i in range(self.game.size + 1):
            y = self.offset + i * self.cell
            self.t.penup()
            self.t.goto(self.offset, y)
            self.t.setheading(0)
            self.t.pendown()
            self.t.forward(board_px)

    def _draw_tile(self, row, col, value):
        # Математика вместо словаря coords на 16 элементов
        x = self.offset + col * self.cell + self.cell / 2
        y = -self.offset - row * self.cell - self.cell / 2

        color = self.TILE_COLORS.get(value, "#D0CA98")
        self.t.fillcolor(color)

        self.t.penup()
        self.t.goto(x - self.cell / 2, y - self.cell / 2)
        self.t.pendown()
        self.t.begin_fill()
        for _ in range(4):
            self.t.forward(self.cell)
            self.t.left(90)
        self.t.end_fill()

        font_size = 24 if value < 100 else 20 if value < 1000 else 16
        self.t.color("#6B635A")
        self.t.penup()
        self.t.goto(x, y - font_size / 2)
        self.t.write(str(value), align="center", font=("Arial", font_size, "bold"))

    def _draw_hud(self):
        """Отрисовка счета и подсказки по клавишам."""
        top_y = -self.offset + 20
        self.t.penup()
        self.t.goto(self.offset, top_y)
        self.t.color("#776E65")
        self.t.write(f"Счёт: {self.game.score}", align="left", font=("Arial", 24, "bold"))

        bottom_y = self.offset - 35
        self.t.goto(self.offset, bottom_y)
        self.t.write(
            "WASD — ход | K — сохранить | L — загрузить | R — заново | Z — отменить ход",
            align="left",
            font=("Arial", 10, "normal")
        )

    def render(self):
        """Полная перерисовка текущего состояния поля."""
        self.t.clear()
        self._draw_grid()
        for r in range(self.game.size):
            for c in range(self.game.size):
                val = self.game.board[r][c]
                if val != 0:
                    self._draw_tile(r, c, val)
        self._draw_hud()
        turtle.update()

    def _show_end_screen(self, text, color):
        self.is_finished = True
        self.t.clear()
        self.t.penup()
        self.t.goto(0, 0)
        self.t.color(color)
        self.t.write(text, align="center", font=("Arial", 36, "bold"))

        self.t.goto(0, -45)
        self.t.color("#776E65")
        self.t.write("Нажмите R, чтобы начать заново", align="center", font=("Arial", 14, "normal"))
        turtle.update()
        self.game.save_stats()

    def handle_move(self, direction):
        if self.is_finished:
            return
        if self.game.move(direction):
            self.render()
            if self.game.has_won():
                self._show_end_screen(f"Счёт: {self.game.score}. ПОБЕДА!", "#00AA00")
            elif self.game.is_game_over():
                self._show_end_screen("Игра окончена!", "#776E65")

    def handle_undo(self):
        if self.game.undo():
            self.is_finished = False
            self.render()

    def handle_save(self):
        self.game.save_game()
        print("Игра сохранена в save_2048.json")

    def handle_load(self):
        if self.game.load_game():
            # Пересчитываем offset на случай, если загрузили поле другого размера
            self.offset = -(self.game.size * self.cell) / 2
            self.is_finished = False
            self.render()
            print("Сохранение загружено!")
        else:
            print("Файл сохранения не найден или поврежден.")

    def handle_restart(self):
        self.game.reset()
        self.is_finished = False
        self.render()

    def register_keys(self):
        self.screen.onkey(lambda: self.handle_move('w'), "w")
        self.screen.onkey(lambda: self.handle_move('s'), "s")
        self.screen.onkey(lambda: self.handle_move('a'), "a")
        self.screen.onkey(lambda: self.handle_move('d'), "d")
        self.screen.onkey(self.handle_save, "k")
        self.screen.onkey(self.handle_load, "l")
        self.screen.onkey(self.handle_restart, "r")
        self.screen.onkey(self.handle_undo, "z")

    def run(self):
        self.render()
        self.register_keys()
        self.screen.listen()
        turtle.done()