import json
from flask import Flask, render_template

app = Flask(__name__)

def load_players():
    with open("squad.json", "r") as f:
        return json.load(f)
    
@app.route("/")
def home():
    players = load_players()
    return render_template("index.html", players=players)

if __name__ == "__main__":
    app.run(debug=True)