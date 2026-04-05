#!/usr/bin/env python3
"""
Mini Hearthstone Demo - Консольная демо-версия карточной игры
"""

import random
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class CardType(Enum):
    MINION = "Существо"
    SPELL = "Заклинание"


@dataclass
class Card:
    name: str
    cost: int
    card_type: CardType
    attack: int = 0
    health: int = 0
    description: str = ""
    
    def __str__(self):
        if self.card_type == CardType.MINION:
            return f"{self.name} ({self.cost}) [{self.attack}/{self.health}] - {self.description}"
        else:
            return f"{self.name} ({self.cost}) - {self.description}"


@dataclass
class MinionOnBoard:
    card: Card
    can_attack: bool = True
    max_health: int = 0
    
    def __post_init__(self):
        self.max_health = self.card.health


@dataclass
class Player:
    name: str
    health: int = 30
    mana: int = 0
    max_mana: int = 0
    hand: List[Card] = field(default_factory=list)
    board: List[MinionOnBoard] = field(default_factory=list)
    deck: List[Card] = field(default_factory=list)
    
    def draw_card(self):
        if self.deck:
            card = self.deck.pop()
            self.hand.append(card)
            print(f"{self.name} вытянул: {card.name}")
    
    def start_turn(self):
        if self.max_mana < 10:
            self.max_mana += 1
        self.mana = self.max_mana
        # Восстанавливаем возможность атаки существам
        for minion in self.board:
            minion.can_attack = True
        self.draw_card()
        print(f"\n=== Ход игрока: {self.name} ===")
        print(f"Мана: {self.mana}/{self.max_mana}, Здоровье: {self.health}")
    
    def can_play_card(self, card: Card) -> bool:
        return card.cost <= self.mana
    
    def play_minion(self, card_index: int):
        if card_index < 0 or card_index >= len(self.hand):
            print("Неверный индекс карты!")
            return False
        
        card = self.hand[card_index]
        if card.card_type != CardType.MINION:
            print("Это не существо!")
            return False
        
        if not self.can_play_card(card):
            print("Недостаточно маны!")
            return False
        
        if len(self.board) >= 7:
            print("На поле уже 7 существ! Нельзя сыграть больше.")
            return False
        
        self.mana -= card.cost
        self.hand.pop(card_index)
        minion = MinionOnBoard(card=card, can_attack=False, max_health=card.health)
        self.board.append(minion)
        print(f"{self.name} сыграл: {card.name} [{card.attack}/{card.health}]")
        return True
    
    def attack_with_minion(self, minion_index: int, target_player: 'Player'):
        if minion_index < 0 or minion_index >= len(self.board):
            print("Неверный индекс существа!")
            return False
        
        minion = self.board[minion_index]
        if not minion.can_attack:
            print("Это существо уже атаковало в этом ходу!")
            return False
        
        if minion.card.attack <= 0:
            print("У существа нет атаки!")
            return False
        
        # Атакуем лицо противника
        print(f"{minion.card.name} атакует {target_player.name}!")
        target_player.health -= minion.card.attack
        minion.can_attack = False
        print(f"Нанесено {minion.card.attack} урона. Здоровье {target_player.name}: {target_player.health}")
        return True
    
    def attack_minion_vs_minion(self, attacker_index: int, defender_index: int, defender_player: 'Player'):
        if attacker_index < 0 or attacker_index >= len(self.board):
            print("Неверный индекс атакующего!")
            return False
        
        if defender_index < 0 or defender_index >= len(defender_player.board):
            print("Неверный индекс защищающегося!")
            return False
        
        attacker = self.board[attacker_index]
        defender = defender_player.board[defender_index]
        
        if not attacker.can_attack:
            print("Это существо уже атаковало!")
            return False
        
        print(f"{attacker.card.name} атакует {defender.card.name}!")
        
        # Боевой урон
        defender.card.health -= attacker.card.attack
        attacker.card.health -= defender.card.attack
        
        print(f"Урон: {attacker.card.name} получает {defender.card.attack}, {defender.card.name} получает {attacker.card.attack}")
        
        # Проверка на смерть
        if defender.card.health <= 0:
            print(f"{defender.card.name} погибает!")
            defender_player.board.pop(defender_index)
        
        if attacker.card.health <= 0:
            print(f"{attacker.card.name} погибает!")
            self.board.pop(attacker_index)
        else:
            attacker.can_attack = False
        
        return True


def create_basic_deck() -> List[Card]:
    """Создает базовую колоду из 20 карт"""
    cards = [
        # Дешевые существа
        Card("Волк", 1, CardType.MINION, 1, 1, "Быстрое существо"),
        Card("Гоблин", 1, CardType.MINION, 2, 1, "Хрупкий, но агрессивный"),
        Card("Пехотинец", 2, CardType.MINION, 2, 3, "Обычный воин"),
        Card("Охотник", 2, CardType.MINION, 3, 2, "Любит охотиться"),
        Card("Жрец", 3, CardType.MINION, 2, 4, "Лечит союзников"),
        Card("Рыцарь", 3, CardType.MINION, 3, 4, "Закован в броню"),
        Card("Огр", 4, CardType.MINION, 5, 4, "Сильный, но глупый"),
        Card("Тролль", 4, CardType.MINION, 4, 5, "Хорошо регенерирует"),
        Card("Горный великан", 5, CardType.MINION, 6, 6, "Огромное существо"),
        Card("Дракон", 6, CardType.MINION, 7, 7, "Дыхание огня"),
        Card("Архангел", 7, CardType.MINION, 8, 8, "Божественная сила"),
        Card("Титан", 8, CardType.MINION, 9, 9, "Древняя мощь"),
        Card("Левиафан", 9, CardType.MINION, 10, 10, "Морское чудовище"),
        Card("Йог-Сарон", 10, CardType.MINION, 12, 12, "Древнее зло"),
        
        # Заклинания (упрощенно - только урон)
        Card("Огненный шар", 2, CardType.SPELL, 0, 0, "Наносит 3 урона врагу"),
        Card("Молния", 1, CardType.SPELL, 0, 0, "Наносит 2 урона"),
        Card("Ледяная стрела", 1, CardType.SPELL, 0, 0, "Наносит 1 урон"),
        Card("Святая кара", 3, CardType.SPELL, 0, 0, "Наносит 4 урона"),
        Card("Метеорит", 5, CardType.SPELL, 0, 0, "Наносит 6 урона"),
        Card("Апокалипсис", 7, CardType.SPELL, 0, 0, "Уничтожает всех существ"),
    ]
    
    deck = cards * 1  # По одной копии каждой карты
    random.shuffle(deck)
    return deck


def display_game_state(player1: Player, player2: Player):
    """Отображает текущее состояние игры"""
    print("\n" + "="*60)
    print(f"ИГРОК 2: {player2.name}")
    print(f"Здоровье: {player2.health} | Мана: {player2.mana}/{player2.max_mana}")
    print(f"Карт в руке: {len(player2.hand)}")
    print("Поле:")
    if player2.board:
        for i, minion in enumerate(player2.board):
            status = "✓" if minion.can_attack else "✗"
            print(f"  [{i}] {minion.card.name} [{minion.card.attack}/{minion.card.health}] {status}")
    else:
        print("  (пусто)")
    
    print("-"*60)
    print(f"ИГРОК 1: {player1.name}")
    print(f"Здоровье: {player1.health} | Мана: {player1.mana}/{player1.max_mana}")
    print(f"Карт в руке: {len(player1.hand)}")
    print("Поле:")
    if player1.board:
        for i, minion in enumerate(player1.board):
            status = "✓" if minion.can_attack else "✗"
            print(f"  [{i}] {minion.card.name} [{minion.card.attack}/{minion.card.health}] {status}")
    else:
        print("  (пусто)")
    print("="*60)


def show_hand(player: Player):
    """Показывает руку игрока"""
    print("\nВАША РУКА:")
    for i, card in enumerate(player.hand):
        playable = "✓" if player.can_play_card(card) else "✗"
        print(f"  [{i}] {playable} {card}")


def player_turn(player: Player, opponent: Player):
    """Ход игрока"""
    player.start_turn()
    
    while True:
        display_game_state(player, opponent)
        show_hand(player)
        
        print("\nДействия:")
        print("  [0-N] Сыграть существо (номер карты)")
        print("  [a] Атаковать существом вражеского игрока")
        print("  [b] Атаковать существом вражеское существо")
        print("  [e] Завершить ход")
        print("  [q] Выход из игры")
        
        choice = input("\nВаш выбор: ").strip().lower()
        
        if choice == 'q':
            print("Выход из игры...")
            return False
        
        elif choice == 'e':
            print("Ход завершен!")
            break
        
        elif choice == 'a':
            # Атака по лицу
            if not player.board:
                print("У вас нет существ на поле!")
                continue
            
            print("\nВаши существа для атаки:")
            for i, minion in enumerate(player.board):
                if minion.can_attack:
                    print(f"  [{i}] {minion.card.name} [{minion.card.attack}/{minion.card.health}]")
            
            try:
                idx = int(input("Выберите существо для атаки: "))
                player.attack_with_minion(idx, opponent)
            except (ValueError, IndexError):
                print("Неверный ввод!")
        
        elif choice == 'b':
            # Атака по существу
            if not player.board:
                print("У вас нет существ на поле!")
                continue
            
            if not opponent.board:
                print("У противника нет существ на поле!")
                continue
            
            print("\nВаши существа для атаки:")
            for i, minion in enumerate(player.board):
                if minion.can_attack:
                    print(f"  [{i}] {minion.card.name} [{minion.card.attack}/{minion.card.health}]")
            
            print("\nСущества противника:")
            for i, minion in enumerate(opponent.board):
                print(f"  [{i}] {minion.card.name} [{minion.card.attack}/{minion.card.health}]")
            
            try:
                attacker_idx = int(input("Выберите атакующее существо: "))
                defender_idx = int(input("Выберите цель для атаки: "))
                player.attack_minion_vs_minion(attacker_idx, defender_idx, opponent)
            except (ValueError, IndexError):
                print("Неверный ввод!")
        
        else:
            # Попытка сыграть карту
            try:
                card_idx = int(choice)
                card = player.hand[card_idx] if 0 <= card_idx < len(player.hand) else None
                
                if card is None:
                    print("Неверный номер карты!")
                    continue
                
                if card.card_type == CardType.MINION:
                    player.play_minion(card_idx)
                else:
                    print("Заклинания пока не поддерживаются в этой демо-версии!")
            except ValueError:
                print("Неверный ввод!")
            except IndexError:
                print("Неверный номер карты!")
    
    return True


def ai_turn(ai: Player, human: Player):
    """Простой ИИ для противника"""
    ai.start_turn()
    print(f"\n=== Ход ИИ: {ai.name} ===")
    
    # ИИ играет доступных существ
    played_cards = []
    for i, card in enumerate(ai.hand[:]):
        if card.card_type == CardType.MINION and ai.can_play_card(card):
            if len(ai.board) < 7:
                ai.play_minion(ai.hand.index(card))
                played_cards.append(card)
    
    # ИИ атакует всеми доступными существами
    for i, minion in enumerate(ai.board):
        if minion.can_attack and minion.card.attack > 0:
            # Простая стратегия - всегда атаковать лицо
            ai.attack_with_minion(i, human)
    
    print("ИИ завершил ход!")


def main():
    """Основная функция игры"""
    print("""
    ╔═══════════════════════════════════════════════════╗
    ║     HEARTHSTONE MINI DEMO - Консольная версия     ║
    ╠═══════════════════════════════════════════════════╣
    ║  Добро пожаловать в мини-демоверсию Hearthstone!  ║
    ║                                                   ║
    ║  Правила:                                         ║
    ║  • Каждый ход вы получаете +1 к макс. мане        ║
    ║  • Мана восстанавливается в начале хода           ║
    ║  • Сыграйте существо, чтобы атаковать             ║
    ║  • Атакуйте противника или его существ            ║
    ║  • Победите, снизив здоровье врага до 0!          ║
    ╚═══════════════════════════════════════════════════╝
    """)
    
    # Создаем игроков
    player_name = input("Введите ваше имя: ").strip() or "Герой"
    
    player1 = Player(
        name=player_name,
        deck=create_basic_deck()
    )
    
    player2 = Player(
        name="ИИ Противник",
        deck=create_basic_deck()
    )
    
    # Начальные карты (по 3)
    print("\nРаздача начальных карт...")
    for _ in range(3):
        player1.draw_card()
        player2.draw_card()
    
    print(f"\n{player1.name} начинает первым!")
    
    # Игровой цикл
    current_player = player1
    opponent = player2
    turn_count = 0
    
    while player1.health > 0 and player2.health > 0:
        turn_count += 1
        print(f"\n>>> ХОД {turn_count} <<<")
        
        if current_player == player1:
            # Ход игрока
            if not player_turn(player1, player2):
                break
        else:
            # Ход ИИ
            ai_turn(player2, player1)
        
        # Проверка победы
        if player2.health <= 0:
            print("\n" + "🎉"*20)
            print(f"ПОБЕДА! {player1.name} выиграл игру!")
            print("🎉"*20)
            break
        
        if player1.health <= 0:
            print("\n" + "💀"*20)
            print(f"ПОРАЖЕНИЕ! {player2.name} выиграл игру!")
            print("💀"*20)
            break
        
        # Смена хода
        current_player, opponent = opponent, current_player
    
    print("\nСпасибо за игру!")
    print(f"Финальный счет: {player1.name}: {player1.health} HP | {player2.name}: {player2.health} HP")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nИгра прервана пользователем.")
    except Exception as e:
        print(f"\nПроизошла ошибка: {e}")
        import traceback
        traceback.print_exc()
