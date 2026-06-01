# test_rps_game.py
# Unit-тесты для модуля rps_game.py
# Часть тестов намеренно "падает" на внесённых ошибках (BUG-1, BUG-2, BUG-3)
# Запуск: pytest test_rps_game.py -v

import pytest
from rps_game import (
    Move,
    Statistics,
    AIPlayer,
    determine_winner,
    validate_player_input,
    play_round,
)


# Блок 1. Тесты правил игры (чёрный ящик)

class TestDetermineWinner:
    # Проверяет все 9 комбинаций ходов.

    def test_rock_beats_scissors(self):
        assert determine_winner(Move.ROCK, Move.SCISSORS) == "player"

    def test_scissors_beats_paper(self):
        assert determine_winner(Move.SCISSORS, Move.PAPER) == "player"

    def test_paper_beats_rock(self):
        assert determine_winner(Move.PAPER, Move.ROCK) == "player"

    def test_scissors_loses_to_rock(self):
        assert determine_winner(Move.SCISSORS, Move.ROCK) == "ai"

    def test_paper_loses_to_scissors(self):
        assert determine_winner(Move.PAPER, Move.SCISSORS) == "ai"

    def test_rock_loses_to_paper(self):
        assert determine_winner(Move.ROCK, Move.PAPER) == "ai"

    # Следующие три теста УПАДУТ из-за BUG-2
    def test_draw_rock_rock(self):
        # BUG-2: возвращает 'ai' вместо 'draw'.
        assert determine_winner(Move.ROCK, Move.ROCK) == "draw"

    def test_draw_scissors_scissors(self):
        # BUG-2: возвращает 'ai' вместо 'draw'.
        assert determine_winner(Move.SCISSORS, Move.SCISSORS) == "draw"

    def test_draw_paper_paper(self):
        # BUG-2: возвращает 'ai' вместо 'draw'.
        assert determine_winner(Move.PAPER, Move.PAPER) == "draw"


# Блок 2. Тесты статистики (белый ящик)

class TestStatistics:
    def test_initial_state(self):
        stats = Statistics()
        assert stats.player_wins == 0
        assert stats.ai_wins == 0
        assert stats.draws == 0

    def test_record_player_win(self):
        stats = Statistics()
        stats.record("player")
        assert stats.player_wins == 1

    # Этот тест УПАДЁТ из-за BUG-1
    def test_record_ai_win(self):
        # BUG-1: ai_wins не увеличивается, увеличивается player_wins.
        stats = Statistics()
        stats.record("ai")
        assert stats.ai_wins == 1

    def test_record_draw(self):
        stats = Statistics()
        stats.record("draw")
        assert stats.draws == 1

    def test_total_games_counts_all(self):
        stats = Statistics()
        stats.record("player")
        stats.record("ai")
        stats.record("draw")
        assert stats.total_games() == 3

    def test_summary_no_games(self):
        stats = Statistics()
        assert stats.summary() == "Игр не было сыграно."

    def test_summary_after_games(self):
        stats = Statistics()
        stats.record("player")
        stats.record("draw")
        summary = stats.summary()
        assert "Всего игр: 2" in summary


# ────────────────────────────────────────────────────────────────
# Блок 3. Тесты валидации ввода (граничные значения, чёрный ящик)
# ────────────────────────────────────────────────────────────────

class TestValidatePlayerInput:
    @pytest.mark.parametrize("raw", ["1", "к", "камень", "Камень", "КАМЕНЬ"])
    def test_rock_aliases(self, raw):
        assert validate_player_input(raw) == Move.ROCK

    @pytest.mark.parametrize("raw", ["2", "н", "ножницы"])
    def test_scissors_aliases(self, raw):
        assert validate_player_input(raw) == Move.SCISSORS

    @pytest.mark.parametrize("raw", ["3", "бумага"])
    def test_paper_aliases(self, raw):
        assert validate_player_input(raw) == Move.PAPER

    # Этот тест УПАДЁТ из-за BUG-3
    def test_paper_short_alias_b(self):
        """BUG-3: 'б' не зарегистрирована как псевдоним бумаги."""
        assert validate_player_input("б") == Move.PAPER

    def test_invalid_input_returns_none(self):
        assert validate_player_input("xyz") is None

    def test_empty_input_returns_none(self):
        assert validate_player_input("") is None

    def test_whitespace_trimmed(self):
        assert validate_player_input("  1  ") == Move.ROCK


# ────────────────────────────────────────────────────────────────
# Блок 4. Тесты AI через внедрение зависимости (серый ящик)
# ────────────────────────────────────────────────────────────────

class TestAIPlayer:
    def test_deterministic_rock(self):
        """Dependency Injection: AI всегда возвращает камень."""
        ai = AIPlayer(move_provider=lambda: Move.ROCK)
        assert ai.choose() == Move.ROCK

    def test_deterministic_paper(self):
        ai = AIPlayer(move_provider=lambda: Move.PAPER)
        assert ai.choose() == Move.PAPER

    def test_random_move_is_valid_move(self):
        """Без DI результат всегда является допустимым ходом."""
        ai = AIPlayer()
        for _ in range(30):
            assert ai.choose() in list(Move)

    def test_distribution_is_roughly_uniform(self):
        """Проверка равномерности распределения генератора ходов (статистический тест)."""
        ai = AIPlayer()
        counts = {m: 0 for m in Move}
        n = 3000
        for _ in range(n):
            counts[ai.choose()] += 1
        # Каждый ход должен встретиться примерно n/3 раз (+/- 15%)
        expected = n / 3
        tolerance = expected * 0.15
        for move, count in counts.items():
            assert abs(count - expected) < tolerance, (
                f"{move.name}: {count} выходит за пределы допустимого отклонения"
            )


# ────────────────────────────────────────────────────────────────
# Блок 5. Интеграционный тест полного раунда
# ────────────────────────────────────────────────────────────────

class TestPlayRound:
    def test_player_wins_round(self):
        ai = AIPlayer(move_provider=lambda: Move.SCISSORS)
        stats = Statistics()
        result = play_round(Move.ROCK, ai, stats)
        assert result["result"] == "player"
        assert result["player_move"] == Move.ROCK
        assert result["ai_move"] == Move.SCISSORS

    def test_ai_wins_round(self):
        ai = AIPlayer(move_provider=lambda: Move.PAPER)
        stats = Statistics()
        result = play_round(Move.ROCK, ai, stats)
        assert result["result"] == "ai"

    # Этот тест УПАДЁТ из-за BUG-2 (ничья не определяется корректно)
    def test_draw_round(self):
        """BUG-2: раунд с одинаковыми ходами должен давать ничью."""
        ai = AIPlayer(move_provider=lambda: Move.ROCK)
        stats = Statistics()
        result = play_round(Move.ROCK, ai, stats)
        assert result["result"] == "draw"

    # Этот тест УПАДЁТ из-за BUG-1 (счётчик ai_wins не обновляется)
    def test_stats_updated_on_ai_win(self):
        """BUG-1: после победы AI счётчик ai_wins должен вырасти на 1."""
        ai = AIPlayer(move_provider=lambda: Move.PAPER)
        stats = Statistics()
        play_round(Move.ROCK, ai, stats)
        assert stats.ai_wins == 1
