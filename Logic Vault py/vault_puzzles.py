"""vault_puzzles.py - user-defined module with the room functions (Version 3)."""
import random

PENALTY = 10
CLUE_FILE = "clues.txt"
FALLBACK = ("pen book pen desk book pen chalk", "code bug code test bug code fix")
BASES = ((3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29))


def run_room(player, validate, last=False):
    """Shared answer loop. validate(text) -> True/False, or raises ValueError when invalid."""
    while True:
        reply = input(">> ").strip()
        if reply.lower() == "quit":
            return False
        try:
            if validate(reply):
                if not last:
                    print("Door opened!")
                return True
            print(f"Wrong. {PENALTY}-second penalty.")
        except ValueError:
            print(f"Invalid input. {PENALTY}-second penalty.")
        player.add_penalty(PENALTY)


def room1_prime(player):
    n = random.randint(10, 90)
    p = n + 1
    while True:                                   # search upward for the next prime
        divisor, prime = 2, p > 1
        while divisor * divisor <= p:
            if p % divisor == 0:
                prime = False
                break
            divisor += 1
        if prime:
            break
        p += 1
    print(f"\nROOM 1: Enter the next prime number after {n}.")
    return run_room(player, lambda t: int(t) == p)


def room2_fibonacci(player):
    x, y = random.randint(1, 9), random.randint(1, 9)
    seq = [x, y]
    for _ in range(5):
        seq.append(seq[-1] + seq[-2])
    nxt = seq[-1] + seq[-2]
    print(f"\nROOM 2: {', '.join(str(s) for s in seq)}, ?")
    return run_room(player, lambda t: int(t) == nxt)


def right_angled(t):
    s = sorted(t)
    return s[0] ** 2 + s[1] ** 2 == s[2] ** 2


def room3_triangle(player):
    k = random.choice((1, 2, 3))
    good = tuple(k * v for v in random.choice(BASES))
    pool = [good]
    while len(pool) < 3:
        # perturb a side of the right triangle, so the distractors look believable
        bad = list(good)
        bad[random.randrange(3)] += random.choice((-2, -1, 1, 2, 3))
        bad = tuple(sorted(bad))
        if min(bad) > 0 and bad[0] + bad[1] > bad[2] and not right_angled(bad) and bad not in pool:
            pool.append(bad)
    random.shuffle(pool)
    names = "ABC"
    key = names[pool.index(good)]
    print("\nROOM 3: Which is a right-angled triangle?")
    print("   ".join(f"{names[i]}. {pool[i]}" for i in range(len(pool))))

    def validate(t):
        if len(t) != 1 or t.upper() not in names:
            raise ValueError
        return t.upper() == key

    return run_room(player, validate)


def triple_of(line):
    freq = {}
    for w in line.lower().split():
        freq[w] = freq.get(w, 0) + 1
    hits = [w for w in freq if freq[w] == 3]
    return hits[0] if len(hits) == 1 else None


def read_clue_file():
    try:
        with open(CLUE_FILE, "r", encoding="utf-8") as f:
            rows = [r.strip() for r in f.read().splitlines() if r.strip()]
    except OSError:
        print(f"(Could not open {CLUE_FILE}; using the fallback clues.)")
        rows = list(FALLBACK)
    rows = [r for r in rows if triple_of(r)]
    return rows if rows else list(FALLBACK)


def room4_secret_file(player):
    row = random.choice(read_clue_file())
    target = triple_of(row)
    print(f"\nROOM 4: The file contains: {row}")
    print("Which word appears exactly three times?")

    def validate(t):
        if t == "":
            raise ValueError
        return t.lower() == target

    return run_room(player, validate, last=True)
