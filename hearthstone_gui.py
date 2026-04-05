#!/usr/bin/env python3
"""
Mini Hearthstone Demo - Графическая версия с использованием tkinter
Запустите файл, чтобы открыть игру в отдельном окне.
"""

import tkinter as tk
from tkinter import messagebox, simpledialog
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum
import random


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
        if self.deck and len(self.hand) < 10:
            card = self.deck.pop()
            self.hand.append(card)
            return card
        return None
    
    def start_turn(self):
        if self.max_mana < 10:
            self.max_mana += 1
        self.mana = self.max_mana
        for minion in self.board:
            minion.can_attack = True
        self.draw_card()


def create_basic_deck() -> List[Card]:
    """Создает базовую колоду из 20 карт"""
    cards = [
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
        Card("Огненный шар", 2, CardType.SPELL, 0, 0, "Наносит 3 урона врагу"),
        Card("Молния", 1, CardType.SPELL, 0, 0, "Наносит 2 урона"),
        Card("Ледяная стрела", 1, CardType.SPELL, 0, 0, "Наносит 1 урон"),
        Card("Святая кара", 3, CardType.SPELL, 0, 0, "Наносит 4 урона"),
        Card("Метеорит", 5, CardType.SPELL, 0, 0, "Наносит 6 урона"),
        Card("Апокалипсис", 7, CardType.SPELL, 0, 0, "Уничтожает всех существ"),
    ]
    deck = cards * 1
    random.shuffle(deck)
    return deck


class HearthstoneGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Hearthstone Mini Demo")
        self.root.geometry("1000x700")
        self.root.configure(bg="#2c1810")
        
        # Инициализация игроков
        player_name = simpledialog.askstring("Имя игрока", "Введите ваше имя:", initialvalue="Герой")
        if not player_name:
            player_name = "Герой"
        
        self.player1 = Player(name=player_name, deck=create_basic_deck())
        self.player2 = Player(name="ИИ Противник", deck=create_basic_deck())
        
        # Начальная раздача
        for _ in range(3):
            self.player1.draw_card()
            self.player2.draw_card()
        
        self.current_player = self.player1
        self.selected_minion_index = None
        self.game_over = False
        
        self.create_widgets()
        self.update_display()
    
    def create_widgets(self):
        # Верхняя панель - Противник
        self.opponent_frame = tk.Frame(self.root, bg="#4a2c18", height=150)
        self.opponent_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.opponent_info = tk.Label(self.opponent_frame, text="", fg="white", bg="#4a2c18", font=("Arial", 12, "bold"))
        self.opponent_info.pack(side=tk.LEFT, padx=10)
        
        self.opponent_board_frame = tk.Frame(self.opponent_frame, bg="#4a2c18")
        self.opponent_board_frame.pack(side=tk.RIGHT, padx=10)
        
        # Центральная панель - Информация о ходе
        self.info_frame = tk.Frame(self.root, bg="#1a0f0a", height=50)
        self.info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.turn_label = tk.Label(self.info_frame, text="", fg="#ffd700", bg="#1a0f0a", font=("Arial", 14, "bold"))
        self.turn_label.pack()
        
        # Нижняя панель - Игрок
        self.player_frame = tk.Frame(self.root, bg="#4a2c18", height=250)
        self.player_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.player_board_frame = tk.Frame(self.player_frame, bg="#4a2c18")
        self.player_board_frame.pack(side=tk.TOP, pady=5)
        
        self.player_hand_frame = tk.Frame(self.player_frame, bg="#2c1810")
        self.player_hand_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, pady=5)
        
        # Панель действий
        self.action_frame = tk.Frame(self.root, bg="#1a0f0a")
        self.action_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.end_turn_btn = tk.Button(self.action_frame, text="Завершить ход", command=self.end_turn, 
                                      bg="#28a745", fg="white", font=("Arial", 12, "bold"), padx=20, pady=5)
        self.end_turn_btn.pack(side=tk.RIGHT, padx=10)
        
        self.attack_face_btn = tk.Button(self.action_frame, text="Атаковать лицо", command=self.attack_face,
                                         bg="#dc3545", fg="white", font=("Arial", 10), padx=10, pady=5)
        self.attack_face_btn.pack(side=tk.LEFT, padx=5)
        
        self.status_label = tk.Label(self.action_frame, text="Выберите существо для атаки или сыграйте карту", 
                                     fg="white", bg="#1a0f0a", font=("Arial", 10))
        self.status_label.pack(side=tk.LEFT, padx=10)
    
    def update_display(self):
        if self.game_over:
            return
        
        # Обновление информации о противнике
        opponent_text = f"{self.player2.name}\n❤️ {self.player2.health} | 💧 {self.player2.mana}/{self.player2.max_mana}"
        self.opponent_info.config(text=opponent_text)
        
        # Очистка поля противника
        for widget in self.opponent_board_frame.winfo_children():
            widget.destroy()
        
        for i, minion in enumerate(self.player2.board):
            self.create_minion_card(self.opponent_board_frame, minion, i, is_opponent=True)
        
        # Обновление информации о ходе
        if self.current_player == self.player1:
            self.turn_label.config(text=f"ВАШ ХОД: {self.player1.name} | ❤️ {self.player1.health} | 💧 {self.player1.mana}/{self.player1.max_mana}")
            self.end_turn_btn.config(state=tk.NORMAL)
        else:
            self.turn_label.config(text=f"ХОД ПРОТИВНИКА: {self.player2.name}")
            self.end_turn_btn.config(state=tk.DISABLED)
        
        # Очистка поля игрока
        for widget in self.player_board_frame.winfo_children():
            widget.destroy()
        
        for i, minion in enumerate(self.player1.board):
            self.create_minion_card(self.player_board_frame, minion, i, is_opponent=False)
        
        # Очистка руки игрока
        for widget in self.player_hand_frame.winfo_children():
            widget.destroy()
        
        for i, card in enumerate(self.player1.hand):
            self.create_hand_card(self.player_hand_frame, card, i)
        
        # Проверка победы
        self.check_game_over()
    
    def create_minion_card(self, parent, minion, index, is_opponent):
        frame = tk.Frame(parent, bg="#8b4513", relief=tk.RAISED, bd=2, width=80, height=100)
        frame.pack(side=tk.LEFT, padx=5, pady=5)
        frame.pack_propagate(False)
        
        color = "#cd5c5c" if minion.can_attack else "#696969"
        
        name_label = tk.Label(frame, text=minion.card.name[:10], bg=color, fg="black", font=("Arial", 8, "bold"))
        name_label.pack(fill=tk.X)
        
        stats_label = tk.Label(frame, text=f"⚔{minion.card.attack} ❤{minion.card.health}", 
                               bg=color, fg="black", font=("Arial", 10, "bold"))
        stats_label.pack(expand=True)
        
        cost_label = tk.Label(frame, text=f"💧{minion.card.cost}", bg="#4169e1", fg="white", font=("Arial", 8, "bold"))
        cost_label.place(relx=0.1, rely=0.1)
        
        if not is_opponent and minion.can_attack and self.current_player == self.player1:
            frame.bind("<Button-1>", lambda e, idx=index: self.select_minion(idx))
            name_label.bind("<Button-1>", lambda e, idx=index: self.select_minion(idx))
            stats_label.bind("<Button-1>", lambda e, idx=index: self.select_minion(idx))
    
    def create_hand_card(self, parent, card, index):
        frame = tk.Frame(parent, bg="#daa520", relief=tk.RAISED, bd=2, width=70, height=90)
        frame.pack(side=tk.LEFT, padx=3, pady=5)
        frame.pack_propagate(False)
        
        playable = self.player1.can_play_card(card)
        color = "#ffd700" if playable else "#808080"
        
        name_label = tk.Label(frame, text=card.name[:10], bg=color, fg="black", font=("Arial", 7, "bold"))
        name_label.pack(fill=tk.X)
        
        if card.card_type == CardType.MINION:
            stats_label = tk.Label(frame, text=f"⚔{card.attack} ❤{card.health}", 
                                   bg=color, fg="black", font=("Arial", 9, "bold"))
            stats_label.pack(expand=True)
        else:
            type_label = tk.Label(frame, text="Заклинание", bg=color, fg="black", font=("Arial", 7))
            type_label.pack(expand=True)
        
        cost_label = tk.Label(frame, text=f"💧{card.cost}", bg="#4169e1", fg="white", font=("Arial", 8, "bold"))
        cost_label.place(relx=0.1, rely=0.1)
        
        if playable and card.card_type == CardType.MINION:
            frame.bind("<Button-1>", lambda e, idx=index: self.play_card(idx))
            name_label.bind("<Button-1>", lambda e, idx=index: self.play_card(idx))
            stats_label.bind("<Button-1>", lambda e, idx=index: self.play_card(idx))
    
    def select_minion(self, index):
        if self.current_player != self.player1:
            return
        
        minion = self.player1.board[index]
        if not minion.can_attack:
            self.status_label.config(text="Это существо уже атаковало!")
            return
        
        self.selected_minion_index = index
        self.status_label.config(text=f"Выбрано: {minion.card.name}. Атакуйте лицо или выберите цель!")
        self.update_display()
    
    def attack_face(self):
        if self.selected_minion_index is None:
            self.status_label.config(text="Сначала выберите существо для атаки!")
            return
        
        if self.current_player != self.player1:
            return
        
        minion = self.player1.board[self.selected_minion_index]
        if not minion.can_attack:
            self.status_label.config(text="Это существо уже атаковало!")
            return
        
        self.player2.health -= minion.card.attack
        minion.can_attack = False
        self.status_label.config(text=f"{minion.card.name} атакует {self.player2.name}! Нанесено {minion.card.attack} урона.")
        self.selected_minion_index = None
        self.update_display()
    
    def play_card(self, index):
        if self.current_player != self.player1:
            return
        
        card = self.player1.hand[index]
        if not self.player1.can_play_card(card):
            self.status_label.config(text="Недостаточно маны!")
            return
        
        if card.card_type != CardType.MINION:
            self.status_label.config(text="Заклинания пока не поддерживаются!")
            return
        
        if len(self.player1.board) >= 7:
            self.status_label.config(text="На поле уже 7 существ!")
            return
        
        self.player1.mana -= card.cost
        self.player1.hand.pop(index)
        minion = MinionOnBoard(card=card, can_attack=False, max_health=card.health)
        self.player1.board.append(minion)
        self.status_label.config(text=f"Вы сыграли: {card.name}")
        self.update_display()
    
    def end_turn(self):
        if self.current_player != self.player1:
            return
        
        self.current_player = self.player2
        self.selected_minion_index = None
        self.update_display()
        self.root.after(1000, self.ai_turn)
    
    def ai_turn(self):
        if self.game_over:
            return
        
        self.player2.start_turn()
        
        # ИИ играет карты
        for i, card in enumerate(self.player2.hand[:]):
            if card.card_type == CardType.MINION and self.player2.can_play_card(card) and len(self.player2.board) < 7:
                self.player2.mana -= card.cost
                self.player2.hand.remove(card)
                minion = MinionOnBoard(card=card, can_attack=False, max_health=card.health)
                self.player2.board.append(minion)
        
        # ИИ атакует
        for minion in self.player2.board:
            if minion.can_attack and minion.card.attack > 0:
                self.player1.health -= minion.card.attack
                minion.can_attack = False
        
        self.current_player = self.player1
        self.status_label.config(text="Ход противника завершен. Ваш ход!")
        self.update_display()
    
    def check_game_over(self):
        if self.player2.health <= 0:
            self.game_over = True
            messagebox.showinfo("Победа!", f"🎉 {self.player1.name} выиграл игру! 🎉")
            self.root.quit()
        elif self.player1.health <= 0:
            self.game_over = True
            messagebox.showinfo("Поражение!", f"💀 {self.player2.name} выиграл игру! 💀")
            self.root.quit()


def main():
    root = tk.Tk()
    app = HearthstoneGUI(root)
    root.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Ошибка: {e}")
        import traceback
        traceback.print_exc()
