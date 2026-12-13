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

salah = Player("Salah", "RW", 94)
print(salah.describe())
salah.train()
salah.train()
print(salah.describe())