import json
import os
from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///squad.db"
app.secret_key = "change-this-to-any-long-random-text"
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
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)

with app.app_context():
    db.create_all()
    
@app.route("/")
def home():
    user_id = session.get("user_id")
    players = []
    if user_id:
        players = (Player.query.filter_by(user_id=user_id)
                   .order_by(Player.rating.desc(), Player.name).all())
    return render_template("index.html", players=players,
                           username=session.get("username"))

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
            return redirect("/login")
    return render_template("register.html", error=error)

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            session["user_id"] = user.id
            session["username"] = user.username
            return redirect("/")
        error = "wrong username or password"
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/add", methods=["POST"])
def add():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    rating_text = request.form["rating"]
    rating = int(rating_text) if rating_text else 50
    db.session.add(Player(name=request.form["name"],
                          position=request.form["position"],
                          rating=rating,
                          user_id=user_id))
    db.session.commit()
    return redirect("/")

@app.route("/train/<int:player_id>", methods=["POST"])
def train(player_id):
    player = db.session.get(Player, player_id)
    if player and player.user_id == session.get("user_id"):
       player.rating += 1
       db.session.commit()
    return redirect("/")

@app.route("/remove/<int:player_id>", methods=["POST"])
def remove(player_id):
    player = db.session.get(Player, player_id)
    if player and player.user_id == session.get("user_id"):
       db.session.delete(player)
       db.session.commit()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)