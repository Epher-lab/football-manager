import json

FILE = "squad.json"


def load_players():
    try:
        with open(FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return [
            {"name": "Ronaldo", "position": "ST", "rating": 97},
            {"name": "Haaland", "position": "ST", "rating": 95},
            {"name": "Salah", "position": "RW", "rating": 94},
        ]


def save_players(players):
    with open(FILE, "w") as f:
        json.dump(players, f, indent=2)


players = load_players()

while True:
    print("\n1. View squad")
    print("2. Add player")
    print("3. Remove player")
    print("4. Quit")
    print("5. Show best player")
    print("6. Update rating")

    choice = input("Choose: ")

    if choice == "1":
        for number, player in enumerate(players, start=1):
            print(f"{number}. {player['name']} | {player['position']} | {player['rating']}")

    elif choice == "2":
        name = input("Name: ")
        position = input("Position: ")
        rating = int(input("Rating: "))
        players.append({"name": name, "position": position, "rating": rating})
        save_players(players)

    elif choice == "3":
        name = input("Who to remove: ")
        found = False
        for player in players:
            if player["name"] == name:
                players.remove(player)
                found = True
                break
        if found:
            save_players(players)
        else:
            print("Player not found")

    elif choice == "4":
        break

    elif choice == "5":
        best = players[0]
        for player in players:
            if player["rating"] > best["rating"]:
                best = player
        print(f"Best player: {best['name']} ({best['rating']})")

    elif choice == "6":
        name = input("Which player: ")
        found = False
        for player in players:
            if player["name"] == name:
                player["rating"] = int(input("New rating: "))
                found = True
                break
        if found:
            save_players(players)
        else:
            print("Player not found")

    else:
        print("Invalid choice")