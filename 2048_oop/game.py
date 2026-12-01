import json
import random
import copy
from datetime import datetime

class Game2048:
    def __init__(self, size=4):
        self.size = size
        self.score = 0
        self.board = []
        self.history = []
        self.reset()

    def reset(self):
        """Сбрасывает игру в начальное состояние."""
        self.score = 0
        self.board = [[0] * self.size for _ in range(self.size)]
        self.history = []
        self.add_tile()
        self.add_tile()

    def add_tile(self):
        """Добавляет плитку 2 (90%) или 4 (10%) на случайную пустую клетку."""
        empty_cells = [
            (i, j)
            for i in range(self.size)
            for j in range(self.size)
            if self.board[i][j] == 0
        ]
        if empty_cells:
            i, j = random.choice(empty_cells)
            self.board[i][j] = 2 if random.random() < 0.9 else 4

    def _move_left(self, board):
        """Внутренний метод сдвига и слияния строк влево."""
        moved = False
        points_gained = 0
        for row in board:
            non_zero = [num for num in row if num != 0]
            merged = []
            i = 0
            while i < len(non_zero):
                if i + 1 < len(non_zero) and non_zero[i] == non_zero[i + 1]:
                    new_val = non_zero[i] * 2
                    merged.append(new_val)
                    points_gained += new_val
                    i += 2
                else:
                    merged.append(non_zero[i])
                    i += 1
            merged += [0] * (self.size - len(merged))
            if merged != row:
                moved = True
            row[:] = merged
        return moved, points_gained

    def _rotate_board(self, board, times=1):
        """Поворачивает матрицу поля по часовой стрелке."""
        b = [row[:] for row in board]
        for _ in range(times):
            b = [list(row) for row in zip(*b[::-1])]
        return b

    def move(self, direction):
        """Выполняет ход в заданном направлении ('w', 'a', 's', 'd')."""
        rotations = {'a': 0, 'd': 2, 'w': 3, 's': 1}
        if direction not in rotations:
            return False

        snapshot = (copy.deepcopy(self.board), self.score)

        rotated = self._rotate_board(self.board, rotations[direction])
        moved, points = self._move_left(rotated)
        self.board = self._rotate_board(rotated, (4 - rotations[direction]) % 4)

        if moved:
            self.history.append(snapshot)
            self.score += points
            self.add_tile()
        return moved

    def undo(self):
        """Отменяет последний ход. Возвращает True, если откат выполнен."""
        if not self.history:
            return False
        
        self.board, self.score = self.history.pop()
        return True

    def is_game_over(self):
        """Проверяет, остались ли доступные ходы."""
        if any(0 in row for row in self.board):
            return False
        for i in range(self.size):
            for j in range(self.size - 1):
                if self.board[i][j] == self.board[i][j + 1]:
                    return False
        for i in range(self.size - 1):
            for j in range(self.size):
                if self.board[i][j] == self.board[i + 1][j]:
                    return False
        return True

    def has_won(self):
        """Проверяет, собрана ли плитка 2048."""
        return any(2048 in row for row in self.board)

    def save_game(self, filename="save_2048.json"):
        """Сохраняет текущую партию в JSON."""
        data = {
            "size": self.size,
            "score": self.score,
            "board": self.board
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_game(self, filename="save_2048.json"):
        """Загружает партию из JSON. Возвращает True при успехе."""
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.size = data["size"]
            self.score = data["score"]
            self.board = data["board"]
            self.history = []
            return True
        except (FileNotFoundError, json.JSONDecodeError, KeyError):
            return False

    def save_stats(self, filename="game_stats_2048.txt"):
        """Дописывает результат завершенной игры в лог статистики."""
        max_val = max(max(row) for row in self.board)
        with open(filename, "a", encoding="utf-8") as f:
            f.write(f"Счет: {self.score}\n")
            f.write(f"Максимальное число: {max_val}\n")
            f.write(f"Время: {datetime.now()}\n")
            f.write(f"Поле: {self.board}\n\n")