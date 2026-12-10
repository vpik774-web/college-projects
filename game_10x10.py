import os
import random

# Символы карты
PLAYER = 'P'
EXIT = 'E'
MONSTER = 'M'
WEAPON = 'W'
WALL = '#'
UNKNOWN = '?'
EMPTY = '.'

SIZE = 10
VIEW_RADIUS = 3
NUM_MONSTERS = 4
NUM_WEAPONS = 2


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def random_empty_cell(occupied):
    """Возвращает случайную клетку, которой ещё нет в occupied."""
    while True:
        x = random.randint(0, SIZE - 1)
        y = random.randint(0, SIZE - 1)
        if (x, y) not in occupied:
            return x, y


class Game:
    def __init__(self):
        self.player_x = 0
        self.player_y = 0
        self.exit_pos = (0, 0)
        self.monsters = []      # список (x, y)
        self.weapons = []       # список (x, y)
        self.has_weapon = False
        self.alive = True
        self.won = False
        self._spawn()

    def _spawn(self):
        occupied = set()

        # Игрок
        self.player_x, self.player_y = random_empty_cell(occupied)
        occupied.add((self.player_x, self.player_y))

        # Выход
        ex, ey = random_empty_cell(occupied)
        self.exit_pos = (ex, ey)
        occupied.add((ex, ey))

        # Монстры
        for _ in range(NUM_MONSTERS):
            mx, my = random_empty_cell(occupied)
            self.monsters.append((mx, my))
            occupied.add((mx, my))

        # Оружие
        for _ in range(NUM_WEAPONS):
            wx, wy = random_empty_cell(occupied)
            self.weapons.append((wx, wy))
            occupied.add((wx, wy))

    def in_view(self, x, y):
        """Проверяет, видна ли клетка (x, y) игроку."""
        return abs(x - self.player_x) <= VIEW_RADIUS and abs(y - self.player_y) <= VIEW_RADIUS

    def render(self):
        clear_screen()
        print("=== ПОДЗЕМЕЛЬЕ 10x10 ===")
        print(f"Здоровье: {'ЖИВ' if self.alive else 'МЁРТВ'} | "
              f"Оружие: {'есть (атакуй командой attack)' if self.has_weapon else 'нет'}")
        print(f"Радиус обзора: {VIEW_RADIUS} клетки")
        print()

        # Легенда
        print("Легенда: P=вы, E=выход, M=монстр, W=оружие, ?=туман, .=пусто")
        print()

        for y in range(SIZE):
            row = ""
            for x in range(SIZE):
                if not self.in_view(x, y):
                    row += UNKNOWN + " "
                    continue

                if (x, y) == (self.player_x, self.player_y):
                    row += PLAYER + " "
                elif (x, y) == self.exit_pos:
                    row += EXIT + " "
                elif (x, y) in self.monsters:
                    row += MONSTER + " "
                elif (x, y) in self.weapons:
                    row += WEAPON + " "
                else:
                    row += EMPTY + " "
            print(row)

        print()
        print("Управление: w/a/s/d — движение, attack — удар, exit — выход")

    def move(self, dx, dy):
        nx = self.player_x + dx
        ny = self.player_y + dy

        if not (0 <= nx < SIZE and 0 <= ny < SIZE):
            print("Там стена, дальше не пройти.")
            return

        # Проверка: монстр на клетке?
        if (nx, ny) in self.monsters:
            if self.has_weapon:
                print("На клетке монстр! Используй команду 'attack', чтобы убить его.")
                return
            else:
                print("Ты наступил на монстра без оружия! ТЕБЯ СЪЕЛИ.")
                self.alive = False
                self.player_x, self.player_y = nx, ny
                return

        self.player_x, self.player_y = nx, ny

        # Подбор оружия
        if (nx, ny) in self.weapons:
            self.weapons.remove((nx, ny))
            self.has_weapon = True
            print("Ты подобрал оружие! Теперь можешь атаковать монстров командой 'attack'.")

        # Проверка выхода
        if (nx, ny) == self.exit_pos:
            self.won = True
            print("Ты нашёл ВЫХОД! ПОБЕДА!")

    def attack(self):
        if not self.has_weapon:
            print("У тебя нет оружия — атаковать нечем.")
            return

        # Ищем монстра в радиусе 1 клетки
        killed = []
        for m in self.monsters:
            if abs(m[0] - self.player_x) <= 1 and abs(m[1] - self.player_y) <= 1:
                killed.append(m)

        if not killed:
            print("Рядом нет монстров.")
            return

        for m in killed:
            self.monsters.remove(m)
        print(f"Ты убил {len(killed)} монстра(ов)!")

    def run(self):
        while self.alive and not self.won:
            self.render()
            cmd = input("Команда: ").strip().lower()

            if cmd == 'exit':
                print("Выход из игры.")
                return
            elif cmd == 'w':
                self.move(0, -1)
            elif cmd == 's':
                self.move(0, 1)
            elif cmd == 'a':
                self.move(-1, 0)
            elif cmd == 'd':
                self.move(1, 0)
            elif cmd == 'attack':
                self.attack()
            else:
                print("Неизвестная команда. Используй: w/a/s/d, attack, exit")

        # Финальный экран
        self.render()
        if self.won:
            print("ПОЗДРАВЛЯЕМ! Ты выбрался из подземелья!")
        else:
            print("ИГРА ОКОНЧЕНА. Тебя съели.")


if __name__ == "__main__":
    game = Game()
    game.run()