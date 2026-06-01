# rps_game.py
# Модуль: Игровой движок "Камень-Ножницы-Бумага" с AI-оппонентом
# Версия с намеренно внесёнными ошибками (зашумлённый код)
# Ошибки отмечены комментариями: # BUG-N

import random
from enum import Enum


class Move(Enum):
    ROCK = "Камень"
    SCISSORS = "Ножницы"
    PAPER = "Бумага"


# Карта победителей: ключ побеждает значение
WINNING_MOVES = {
    Move.ROCK: Move.SCISSORS,
    Move.SCISSORS: Move.PAPER,
    Move.PAPER: Move.ROCK,
}


class Statistics:
    """Хранит статистику игровой сессии."""

    def __init__(self):
        self.player_wins = 0
        self.ai_wins = 0
        self.draws = 0

    def record(self, result: str):
        if result == "player":
            self.player_wins += 1
        elif result == "ai":
            # BUG-1: должно быть self.ai_wins += 1,
            #  а не self.player_wins += 1
            self.player_wins += 1
        elif result == "draw":
            self.draws += 1

    def total_games(self) -> int:
        return self.player_wins + self.ai_wins + self.draws

    def summary(self) -> str:
        total = self.total_games()
        if total == 0:
            return "Игр не было сыграно."
        return (
            f"Всего игр: {total}\n"
            f"Победы игрока: {self.player_wins}\n"
            f"Победы AI: {self.ai_wins}\n"
            f"Ничьи: {self.draws}"
        )


class AIPlayer:
    # AI-оппонент. Поддерживает внедрение зависимости для детерминированного тестирования.

    def __init__(self, move_provider=None):
        # move_provider -- функция без аргументов, возвращающая Move.
        # Если None, используется случайный выбор (стандартное поведение).
        self._move_provider = move_provider or self._random_move

    @staticmethod
    def _random_move() -> Move:
        return random.choice(list(Move))

    def choose(self) -> Move:
        return self._move_provider()


def determine_winner(player_move: Move, ai_move: Move) -> str:
    """
    Возвращает строку: 'player', 'ai' или 'draw'.
    BUG-2: условие ничьей стоит ПОСЛЕ проверки победы,
    поэтому при одинаковых ходах функция никогда не вернёт 'draw'.
    """
    
    if WINNING_MOVES[player_move] == ai_move:
        return "player"
    # BUG-2: проверка ничьей должна быть ДО проверки победы AI
    if WINNING_MOVES[ai_move] == player_move:
        return "ai"
    if player_move == ai_move:
        return "draw"
    return "draw"


def validate_player_input(raw: str):
    """
    Преобразует строковый ввод пользователя в Move.
    BUG-3: 'б' (бумага) не добавлена в таблицу сопоставлений.
    """
    mapping = {
        "1": Move.ROCK,
        "к": Move.ROCK,
        "камень": Move.ROCK,
        "2": Move.SCISSORS,
        "н": Move.SCISSORS,
        "ножницы": Move.SCISSORS,
        "3": Move.PAPER,
        # BUG-3: "б" отсутствует -- игрок не может ввести бумагу через 'б'
        "бумага": Move.PAPER,
    }
    return mapping.get(raw.strip().lower())


def play_round(player_move, ai, stats):
    """Разыгрывает один раунд. Возвращает словарь с итогами раунда."""
    ai_move = ai.choose()
    result = determine_winner(player_move, ai_move)
    stats.record(result)
    return {
        "player_move": player_move,
        "ai_move": ai_move,
        "result": result,
    }


def run_game():
    """Интерактивный игровой цикл для запуска из командной строки."""
    print("=== Камень-Ножницы-Бумага ===")
    print("Введите: 1/к/камень, 2/н/ножницы, 3/б/бумага")
    print("Введите 'выход' для завершения.\n")

    stats = Statistics()
    ai = AIPlayer()

    while True:
        raw = input("Ваш ход: ").strip()
        if raw.lower() in ("выход", "exit", "q"):
            break

        player_move = validate_player_input(raw)
        if player_move is None:
            print("Неверный ввод. Попробуйте ещё раз.")
            continue

        round_data = play_round(player_move, ai, stats)

        result_labels = {
            "player": "Вы победили!",
            "ai": "AI победил!",
            "draw": "Ничья!",
        }

        print(f"  Вы:  {round_data['player_move'].value}")
        print(f"  AI:  {round_data['ai_move'].value}")
        print(f"  --> {result_labels[round_data['result']]}\n")

    print("\n--- Итоги сессии ---")
    print(stats.summary())


if __name__ == "__main__":
    run_game()
