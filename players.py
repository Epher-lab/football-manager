import json

FILE = "squad.json"


class Player:
    def __init__(self, name, position, rating):
        self.name = name
        self.position = position
        self.rating = rating

    def describe(self):
        return f"{self.name} | {self.position} | {self.rating}"

    def train(self):
        self.rating += 1
        print(f"{self.name} trained! New rating: {self.rating}")

    def to_dict(self):
        return {"name": self.name, "position": self.position, "rating": self.rating}

def load_players():
    try:
        with open(FILE, "r") as f:
            data = json.load(f)
        return [Player(p["name"], p["position"], p["rating"]) for p in data]
    except FileNotFoundError:
        return [
            Player("Ronaldo", "ST", 97),
            Player("Haaland", "ST", 95),
            Player("Salah", "RW", 94),
        ]

def save_players(players):
    with open(FILE, "w") as f:
        json.dump([p.to_dict() for p in players], f, indent=2)

def find_player(players, name):
    for player in players:
        if player.name == name:
            return player
    return None

players = load_players()

while True:
    print("\n1. View squad")
    print("2. Add player")
    print("3. Remove player")
    print("4. Quit")
    print("5. Show best player")
    print("6. Update rating")
    print("7. Train player")

    choice = input("Choose: ")

    if choice == "1":
        for number, player in enumerate(players, start=1):
            print(f"{number}. {player.describe()}")

    elif choice == "2":
        name = input("Name: ")
        position = input("Position: ")
        rating_text = input("Rating (press Enter for 50): ")
        if rating_text == "":
            rating = 50
        else:
            rating = int(rating_text)
        players.append(Player(name, position, rating))
        save_players(players)

    elif choice == "3":
        player = find_player(players, input("who to remove: "))
        if player:
            players.remove(player)
            save_players(players)
        else:
            print("Player not found")

    elif choice == "4":
        break

    elif choice == "5":
        best = players[0]
        for player in  players:
            if player.rating > best.rating:
                best = player
        print(f"Best player: {best.name} ({best.rating})")

    elif choice == "6":
        player = find_player(players, input("which player: "))
        if player:
            player.rating = int(input("New rating: "))
            save_players(players)
        else:
            print("Player not found")

    elif choice == "7":
        player = find_player(players, input("who to train: "))
        if player:
            player.train()
            save_players(players)
        else:
            print("Player not found")

    else:
        print("Invalid choice")