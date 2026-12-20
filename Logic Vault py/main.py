"""LogicVault - Version 3: Player class, per-room timing, pipe-separated leaderboard file."""
import os
import time
from datetime import datetime

import vault_puzzles as puzzles

SCORE_FILE = "leaderboard.txt"          # one line per score:  name|escape_seconds|DD-MM-YYYY
BANNER = r"""
  _                 _      __     __          _ _
 | |   ___  __ _(_) ___ \ \   / /_ _ _   _| | |_
 | |  / _ \/ _` | |/ __| \ \ / / _` | | | | | __|
 | |_| (_) | (_| | | (__   \ V / (_| | |_| | | |_
 |____\___/ \__, |_|\___|   \_/ \__,_|\__,_|_|\__|
            |___/"""


class Player:
    def __init__(self, name):
        self.name = name
        self.penalties = 0
        self.escape_time = 0
        self.time_taken = 0
        self.room_times = []

    def add_penalty(self, seconds):
        self.penalties += seconds

    def set_result(self, seconds):
        self.time_taken = int(round(seconds))
        self.escape_time = self.time_taken + self.penalties


ROOMS = (("Prime Door", puzzles.room1_prime), ("Fibonacci Lock", puzzles.room2_fibonacci),
         ("Triangle Gate", puzzles.room3_triangle), ("Secret File", puzzles.room4_secret_file))


def read_scores():
    entries = []
    if not os.path.exists(SCORE_FILE):
        return entries
    try:
        with open(SCORE_FILE, encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("|")
                if len(parts) == 3 and parts[1].isdigit():
                    entries.append((parts[0], int(parts[1]), parts[2]))
    except OSError:
        print("Could not read the leaderboard file.")
    return entries


def write_score(player):
    clean_name = player.name.replace("|", "/")
    try:
        with open(SCORE_FILE, "a", encoding="utf-8") as f:
            f.write(f"{clean_name}|{player.escape_time}|{datetime.now():%d-%m-%Y}\n")
    except OSError:
        print("Could not save your score.")


def leaderboard():
    best = sorted(read_scores(), key=lambda e: e[1])[:5]
    print("\n===== LEADERBOARD (Top 5) =====")
    if not best:
        print("No scores yet. Be the first to escape!")
        return
    print(f"{'Rank':<6}{'Name':<14}{'Time':<8}Date")
    for i, (name, secs, day) in enumerate(best, 1):
        print(f"{i:<6}{name:<14}{str(secs) + ' s':<8}{day}")


def new_game():
    name = ""
    while name == "":
        name = input("Enter your name: ").strip()
        if name.lower() == "quit":
            print("Game cancelled. No score saved.")
            return
        if name == "":
            print("Name cannot be empty.")
    player = Player(name)
    print(f"Welcome, {name}. Four doors. Wrong answers cost 10 s. Type 'quit' to leave.")
    begin = time.time()
    for room_name, room in ROOMS:
        room_start = time.time()
        if not room(player):
            print("You gave up. No score saved.")
            return
        player.room_times.append((room_name, round(time.time() - room_start)))
    player.set_result(time.time() - begin)
    print("You escaped!")
    print(f"Time: {player.time_taken} s Penalty: {player.penalties} s Escape time: {player.escape_time} s")
    print("Room times: " + ", ".join(f"{n} {t}s" for n, t in player.room_times))
    write_score(player)


def main():
    print(BANNER)
    while True:
        print("\n===== LOGICVAULT =====")
        print("1. Start game")
        print("2. View leaderboard")
        print("3. Exit")
        choice = input("Enter your choice: ").strip()
        if choice == "1":
            new_game()
        elif choice == "2":
            leaderboard()
        elif choice == "3":
            print("Goodbye!")
            return
        else:
            print("Invalid choice. Choose 1, 2 or 3.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nGame closed.")
