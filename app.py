import json
import os
from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///squad.db"
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

class Player(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(10), nullable=False)
    rating = db.Column(db.Integer, default=50)

with app.app_context():
    db.create_all()
    if Player.query.count() == 0 and os.path.exists("squad.json"):
        with open("squad.json", "r") as f:
            for p in json.load(f):
                db.session.add(Player(**p))
        db.session.commit()
    
@app.route("/")
def home():
    players = Player.query.order_by(Player.rating.desc(), Player.name).all()
    return render_template("index.html", players=players)

@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        if User.query.filter_by(username=username).first():
            error = "Username already taken"
        elif len(password) < 6:
            error = "Password must be at least 6 characters"
        else:
            db.session.add(User(
                username=username,
                password_hash=generate_password_hash(password),
            ))
            db.session.commit()
            return redirect("/")
    return render_template("register.html", error=error)
            

@app.route("/add", methods=["POST"])
def add():
    rating_text = request.form["rating"]
    rating = int(rating_text) if rating_text else 50
    db.session.add(Player(name=request.form["name"],
                          position=request.form["position"],
                          rating=rating))
    db.session.commit()
    return redirect("/")

@app.route("/train/<int:player_id>", methods=["POST"])
def train(player_id):
    player = db.session.get(Player, player_id)
    player.rating += 1
    db.session.commit()
    return redirect("/")

@app.route("/remove/<int:player_id>", methods=["POST"])
def remove(player_id):
    player = db.session.get(Player, player_id)
    db.session.delete(player)
    db.session.commit()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)