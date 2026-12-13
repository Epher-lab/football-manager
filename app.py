import json
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

def load_players():
    with open("squad.json", "r") as f:
        return json.load(f)

def save_players(players):
    with open("squad.json", "w") as f:
        json.dump(players, f, indent=2)
    
@app.route("/")
def home():
    players = load_players()
    return render_template("index.html", players=players)

@app.route("/add", methods=["POST"])
def add():
    players = load_players()
    name = request.form["name"]
    position = request.form["position"]
    rating_text = request.form["rating"]
    rating = int(rating_text) if rating_text else 50
    players.append({"name": name, "position": position, "rating": rating})
    save_players(players)
    return redirect("/")

@app.route("/train/<int:index>", methods=["POST"])
def train(index):
    players = load_players()
    players[index]["rating"] += 1
    save_players(players)
    return redirect("/")

@app.route("/remove/<int:index>", methods=["POST"])
def remove(index):
    players = load_players()
    players.pop(index)
    save_players(players)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)