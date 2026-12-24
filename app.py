import os
import random
from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///squad.db"
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-key")
db = SQLAlchemy(app)


# ---------- Models ----------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)


class Player(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(10), nullable=False)
    rating = db.Column(db.Integer, default=50)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    age = db.Column(db.Integer, default=25)
    pace = db.Column(db.Integer, default=50)
    shooting = db.Column(db.Integer, default=50)
    passing = db.Column(db.Integer, default=50)
    defending = db.Column(db.Integer, default=50)
    physical = db.Column(db.Integer, default=50)
    value = db.Column(db.Integer, default=1000)
    wage = db.Column(db.Integer, default=10)
    contract_years = db.Column(db.Integer, default=3)
    fitness = db.Column(db.Integer, default=100)
    morale = db.Column(db.Integer, default=70)


class Match(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    opponent = db.Column(db.String(100), nullable=False)
    goals_for = db.Column(db.Integer, nullable=False)
    goals_against = db.Column(db.Integer, nullable=False)


class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    strength = db.Column(db.Integer, default=75)
    is_user = db.Column(db.Boolean, default=False)
    played = db.Column(db.Integer, default=0)
    won = db.Column(db.Integer, default=0)
    drawn = db.Column(db.Integer, default=0)
    lost = db.Column(db.Integer, default=0)
    gf = db.Column(db.Integer, default=0)
    ga = db.Column(db.Integer, default=0)
    points = db.Column(db.Integer, default=0)


class Season(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    matchday = db.Column(db.Integer, default=0)
    last_results = db.Column(db.Text, default="")


class Manager(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    training_points = db.Column(db.Integer, default=5)


class Finance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    budget = db.Column(db.Integer, default=80000)


class MarketPlayer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(10), nullable=False)
    rating = db.Column(db.Integer, default=50)
    age = db.Column(db.Integer, default=25)
    pace = db.Column(db.Integer, default=50)
    shooting = db.Column(db.Integer, default=50)
    passing = db.Column(db.Integer, default=50)
    defending = db.Column(db.Integer, default=50)
    physical = db.Column(db.Integer, default=50)
    value = db.Column(db.Integer, default=1000)
    wage = db.Column(db.Integer, default=10)
    contract_years = db.Column(db.Integer, default=3)
    fitness = db.Column(db.Integer, default=100)
    morale = db.Column(db.Integer, default=70)

class MatchLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    match_id = db.Column(db.Integer, db.ForeignKey("match.id"), nullable=False)
    log = db.Column(db.Text, default="")
    shots_for = db.Column(db.Integer, default=0)
    shots_against = db.Column(db.Integer, default=0)
    xg_for = db.Column(db.Float, default=0)
    xg_against = db.Column(db.Float, default=0)
    possession = db.Column(db.Integer, default=50)

with app.app_context():
    db.create_all()


# ---------- Helpers ----------

ATTRS = ["pace", "shooting", "passing", "defending", "physical"]

GROUP_WEIGHTS = {
    "GK": {"defending": 0.6, "physical": 0.3, "passing": 0.1},
    "DEF": {"defending": 0.45, "physical": 0.25, "pace": 0.15, "passing": 0.15},
    "MID": {"passing": 0.4, "defending": 0.2, "shooting": 0.15,
            "physical": 0.15, "pace": 0.1},
    "ATT": {"shooting": 0.4, "pace": 0.3, "passing": 0.15,
            "physical": 0.1, "defending": 0.05},
}

FIRST_NAMES = ["Luca", "Marco", "Diego", "Karim", "Joao", "Mateo", "Omar",
               "Felix", "Hugo", "Ivan", "Leo", "Sami", "Tariq", "Yusuf"]
LAST_NAMES = ["Silva", "Rossi", "Mendez", "Haddad", "Novak", "Costa",
              "Berg", "Okafor", "Duran", "Petrov", "Santos", "Ali"]
STARTER_POSITIONS = ["GK", "GK", "CB", "CB", "CB", "LB", "RB", "CDM",
                     "CM", "CM", "CAM", "LW", "RW", "ST", "ST", "ST"]
OPPONENTS = ["Real Madrid", "Barcelona", "Man City", "Bayern", "PSG",
             "Liverpool", "Inter", "Arsenal", "Juventus", "Dortmund"]
AI_NAMES = ["Real Madrid", "Barcelona", "Man City", "Bayern",
            "PSG", "Liverpool", "Inter"]


def position_group(position):
    position = position.upper()
    if position == "GK":
        return "GK"
    if position in ("CB", "LB", "RB"):
        return "DEF"
    if position in ("LW", "RW", "ST", "CF"):
        return "ATT"
    return "MID"


def calc_overall(attrs, position):
    weights = GROUP_WEIGHTS[position_group(position)]
    return round(sum(attrs[a] * w for a, w in weights.items()))


def calc_value(overall, age):
    base = (max(overall - 45, 1) ** 2) / 25 * 1000
    if age <= 22:
        factor = 1.4
    elif age <= 28:
        factor = 1.0
    elif age <= 31:
        factor = 0.7
    else:
        factor = 0.4
    return int(base * factor)


def build_player_stats(position, target, age):
    weights = GROUP_WEIGHTS[position_group(position)]
    attrs = {}
    for a in ATTRS:
        shift = int((weights.get(a, 0) - 0.2) * 40)
        value = target + shift + random.randint(-4, 4)
        attrs[a] = max(20, min(99, value))
    overall = calc_overall(attrs, position)
    value = calc_value(overall, age)
    return dict(
        rating=overall, age=age, value=value,
        wage=max(1, int(value / 1000 * 1.5)),
        contract_years=random.randint(1, 5),
        fitness=100, morale=70, **attrs,
    )


def get_manager(user_id):
    manager = Manager.query.filter_by(user_id=user_id).first()
    if not manager:
        manager = Manager(user_id=user_id, training_points=5)
        db.session.add(manager)
        db.session.commit()
    return manager


def get_finance(user_id):
    finance = Finance.query.filter_by(user_id=user_id).first()
    if not finance:
        finance = Finance(user_id=user_id, budget=80000)
        db.session.add(finance)
        db.session.commit()
    return finance


def simulate(strength_a, strength_b):
    total = strength_a + strength_b
    chance_a = strength_a / total * 0.4
    chance_b = strength_b / total * 0.4
    goals_a = sum(random.random() < chance_a for _ in range(10))
    goals_b = sum(random.random() < chance_b for _ in range(10))
    return goals_a, goals_b


def user_strength(user_id):
    players = (Player.query.filter_by(user_id=user_id)
               .order_by(Player.rating.desc()).limit(11).all())
    ratings = [p.rating for p in players] + [40] * (11 - len(players))
    return sum(ratings) / 11


def record(team, goals_for, goals_against):
    team.played += 1
    team.gf += goals_for
    team.ga += goals_against
    if goals_for > goals_against:
        team.won += 1
        team.points += 3
    elif goals_for == goals_against:
        team.drawn += 1
        team.points += 1
    else:
        team.lost += 1


def generate_market(user_id):
    MarketPlayer.query.filter_by(user_id=user_id).delete()
    for _ in range(12):
        position = random.choice(STARTER_POSITIONS)
        name = random.choice(FIRST_NAMES) + " " + random.choice(LAST_NAMES)
        age = random.randint(18, 35)
        stats = build_player_stats(position, random.randint(55, 85), age)
        db.session.add(MarketPlayer(name=name, position=position,
                                    user_id=user_id, **stats))
    db.session.commit()

GROUP_COUNTS = (("GK", 1), ("DEF", 4), ("MID", 3), ("ATT", 3))
GROUP_POSITION = {"GK": "GK", "DEF": "CB", "MID": "CM", "ATT": "ST"}

GOAL_LINES = [
    "GOAL! {p} finishes it for {t}!",
    "GOAL! {p} smashes it into the net for {t}!",
    "GOAL! A clinical strike from {p}!",
    "GOAL! {p} makes no mistake. {t} score!",
]
SAVE_LINES = [
    "{p} shoots, but {k} makes a fine save.",
    "{p} tests the keeper and {k} holds on.",
    "Great stop by {k} to deny {p}.",
]
MISS_LINES = [
    "{p} fires wide.",
    "{p} blazes it over the bar.",
    "{p}'s effort is blocked by the defence.",
    "{p} drags the shot just past the post.",
]


def pick_lineup(user_id):
    players = Player.query.filter_by(user_id=user_id).all()
    chosen, used = [], set()
    for group, count in GROUP_COUNTS:
        pool = sorted([p for p in players
                       if position_group(p.position) == group
                       and p.id not in used],
                      key=lambda p: p.rating, reverse=True)
        for p in pool[:count]:
            chosen.append(p)
            used.add(p.id)
    rest = sorted([p for p in players if p.id not in used],
                  key=lambda p: p.rating, reverse=True)
    for p in rest:
        if len(chosen) >= 11:
            break
        chosen.append(p)
    return [{"name": p.name, "group": position_group(p.position),
             "rating": p.rating, "shooting": p.shooting,
             "passing": p.passing, "defending": p.defending}
            for p in chosen]


def make_opponent(strength):
    squad = []
    for group, count in GROUP_COUNTS:
        for _ in range(count):
            stats = build_player_stats(GROUP_POSITION[group],
                                       strength + random.randint(-5, 5),
                                       random.randint(20, 33))
            squad.append({
                "name": random.choice(FIRST_NAMES) + " " + random.choice(LAST_NAMES),
                "group": group, "rating": stats["rating"],
                "shooting": stats["shooting"], "passing": stats["passing"],
                "defending": stats["defending"]})
    return squad


def team_ratings(squad):
    def avg(group, key):
        vals = [p[key] for p in squad if p["group"] == group]
        return sum(vals) / len(vals) if vals else 40
    return {
        "mid": avg("MID", "passing"),
        "defence": avg("DEF", "defending") * 0.7 + avg("GK", "defending") * 0.3,
    }


def simulate_match(my_squad, opp_squad, my_name, opp_name):
    squads = [my_squad, opp_squad]
    names = [my_name, opp_name]
    ratings = [team_ratings(my_squad), team_ratings(opp_squad)]
    possession_me = ratings[0]["mid"] / (ratings[0]["mid"] + ratings[1]["mid"])
    goals, shots, xg = [0, 0], [0, 0], [0.0, 0.0]
    log = ["0' Kick-off: " + my_name + " vs " + opp_name]

    for minute in range(1, 91):
        if minute == 46:
            log.append(f"45' Half-time: {goals[0]} - {goals[1]}")

        if random.random() < 0.04:
            side = random.randint(0, 1)
            outfield = [p for p in squads[side] if p["group"] != "GK"]
            if outfield:
                carded = random.choice(outfield)
                log.append(f"{minute}' Yellow card for {carded['name']} ({names[side]}).")

        if random.random() > 0.30:
            continue

        side = 0 if random.random() < possession_me else 1
        other = 1 - side
        attackers = [p for p in squads[side] if p["group"] in ("ATT", "MID")]
        if not attackers:
            continue
        weights = [p["shooting"] * (1.5 if p["group"] == "ATT" else 0.6)
                   for p in attackers]
        shooter = random.choices(attackers, weights=weights)[0]
        keepers = [p for p in squads[other] if p["group"] == "GK"]
        keeper = keepers[0]["name"] if keepers else "the keeper"

        diff = shooter["shooting"] - ratings[other]["defence"]
        chance = 0.10 + diff / 250 + random.uniform(-0.04, 0.06)
        chance = max(0.03, min(0.45, chance))
        shots[side] += 1
        xg[side] += chance

        roll = random.random()
        if roll < chance:
            goals[side] += 1
            line = random.choice(GOAL_LINES).format(p=shooter["name"], t=names[side])
            log.append(f"{minute}' {line} ({goals[0]} - {goals[1]})")
        elif roll < chance + 0.35:
            log.append(f"{minute}' " + random.choice(SAVE_LINES).format(
                p=shooter["name"], k=keeper))
        else:
            log.append(f"{minute}' " + random.choice(MISS_LINES).format(
                p=shooter["name"]))

    log.append(f"90' Full-time: {names[0]} {goals[0]} - {goals[1]} {names[1]}")
    return {"goals": goals, "shots": shots,
            "xg": [round(xg[0], 2), round(xg[1], 2)],
            "possession": round(possession_me * 100),
            "log": "\n".join(log)}

# ---------- Accounts ----------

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
        error = "Wrong username or password"
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------- Squad ----------

@app.route("/")
def home():
    user_id = session.get("user_id")
    players, matches = [], []
    wins = draws = losses = 0
    points = 0
    budget = 0
    if user_id:
        points = get_manager(user_id).training_points
        budget = get_finance(user_id).budget
        players = (Player.query.filter_by(user_id=user_id)
                   .order_by(Player.rating.desc(), Player.name).all())
        matches = (Match.query.filter_by(user_id=user_id)
                   .order_by(Match.id.desc()).all())
        for m in matches:
            if m.goals_for > m.goals_against:
                wins += 1
            elif m.goals_for == m.goals_against:
                draws += 1
            else:
                losses += 1
    return render_template("index.html", players=players,
                           username=session.get("username"),
                           matches=matches[:5],
                           wins=wins, draws=draws, losses=losses,
                           points=points, budget=budget)


@app.route("/create-club", methods=["POST"])
def create_club():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    if Player.query.filter_by(user_id=user_id).count() == 0:
        for position in STARTER_POSITIONS:
            name = random.choice(FIRST_NAMES) + " " + random.choice(LAST_NAMES)
            age = random.randint(18, 34)
            stats = build_player_stats(position, random.randint(60, 78), age)
            db.session.add(Player(name=name, position=position,
                                  user_id=user_id, **stats))
        db.session.commit()
    return redirect("/")


@app.route("/add", methods=["POST"])
def add():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    rating_text = request.form["rating"]
    target = int(rating_text) if rating_text else 50
    target = max(30, min(99, target))
    position = request.form["position"].upper()
    stats = build_player_stats(position, target, random.randint(18, 33))
    db.session.add(Player(name=request.form["name"], position=position,
                          user_id=user_id, **stats))
    db.session.commit()
    return redirect("/")


@app.route("/train/<int:player_id>", methods=["POST"])
def train(player_id):
    user_id = session.get("user_id")
    player = db.session.get(Player, player_id)
    if player and player.user_id == user_id:
        manager = get_manager(user_id)
        if manager.training_points > 0:
            manager.training_points -= 1
            weights = GROUP_WEIGHTS[position_group(player.position)]
            attr = random.choice(list(weights))
            gain = 2 if player.age <= 23 else 1
            setattr(player, attr, min(99, getattr(player, attr) + gain))
            attrs = {a: getattr(player, a) for a in ATTRS}
            player.rating = calc_overall(attrs, player.position)
            player.value = calc_value(player.rating, player.age)
            db.session.commit()
    return redirect("/")


@app.route("/remove/<int:player_id>", methods=["POST"])
def remove(player_id):
    player = db.session.get(Player, player_id)
    if player and player.user_id == session.get("user_id"):
        db.session.delete(player)
        db.session.commit()
    return redirect("/")


# ---------- Friendly match ----------

@app.route("/play", methods=["POST"])
def play():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    opponent = random.choice(OPPONENTS)
    result = simulate_match(
        pick_lineup(user_id),
        make_opponent(random.randint(70, 90)),
        session["username"] + " FC", opponent)
    match = Match(user_id=user_id, opponent=opponent,
                  goals_for=result["goals"][0],
                  goals_against=result["goals"][1])
    db.session.add(match)
    db.session.flush()
    db.session.add(MatchLog(
        user_id=user_id, match_id=match.id, log=result["log"],
        shots_for=result["shots"][0], shots_against=result["shots"][1],
        xg_for=result["xg"][0], xg_against=result["xg"][1],
        possession=result["possession"]))
    db.session.commit()
    return redirect(f"/match/{match.id}")


@app.route("/match/<int:match_id>")
def match_report(match_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    match = db.session.get(Match, match_id)
    if not match or match.user_id != user_id:
        return redirect("/")
    report = MatchLog.query.filter_by(match_id=match_id).first()
    lines = report.log.splitlines() if report else []
    return render_template("match.html", match=match, report=report,
                           lines=lines, username=session.get("username"))


# ---------- League ----------

@app.route("/league")
def league():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    season = Season.query.filter_by(user_id=user_id).first()
    teams = []
    if season:
        teams = (Team.query.filter_by(user_id=user_id)
                 .order_by(Team.points.desc(),
                           (Team.gf - Team.ga).desc(),
                           Team.gf.desc()).all())
    return render_template("league.html", season=season, teams=teams)


@app.route("/league/start", methods=["POST"])
def league_start():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    Team.query.filter_by(user_id=user_id).delete()
    Season.query.filter_by(user_id=user_id).delete()
    db.session.add(Team(user_id=user_id, is_user=True,
                        name=session["username"] + " FC"))
    for name in AI_NAMES:
        db.session.add(Team(user_id=user_id, name=name,
                            strength=random.randint(70, 90)))
    db.session.add(Season(user_id=user_id))
    db.session.commit()
    return redirect("/league")


@app.route("/league/play", methods=["POST"])
def league_play():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    season = Season.query.filter_by(user_id=user_id).first()
    if not season or season.matchday >= 7:
        return redirect("/league")

    teams = Team.query.filter_by(user_id=user_id).order_by(Team.id).all()
    ids = [t.id for t in teams]
    fixed = ids[0]
    rest = ids[1:]
    r = season.matchday
    if r:
        rest = rest[-r:] + rest[:-r]
    pairs = [
        (fixed, rest[0]),
        (rest[1], rest[6]),
        (rest[2], rest[5]),
        (rest[3], rest[4]),
    ]

    by_id = {t.id: t for t in teams}
    my_strength = user_strength(user_id)
    lines = []
    for home_id, away_id in pairs:
        home = by_id[home_id]
        away = by_id[away_id]
        s_home = my_strength if home.is_user else home.strength
        s_away = my_strength if away.is_user else away.strength
        goals_home, goals_away = simulate(s_home, s_away)
        record(home, goals_home, goals_away)
        record(away, goals_away, goals_home)
        lines.append(f"{home.name} {goals_home} - {goals_away} {away.name}")

    get_manager(user_id).training_points = 5
    season.matchday += 1
    season.last_results = "\n".join(lines)
    db.session.commit()
    return redirect("/league")


# ---------- Transfer market ----------

@app.route("/market")
def market():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    if MarketPlayer.query.filter_by(user_id=user_id).count() == 0:
        generate_market(user_id)
    items = (MarketPlayer.query.filter_by(user_id=user_id)
             .order_by(MarketPlayer.rating.desc()).all())
    return render_template("market.html", items=items,
                           budget=get_finance(user_id).budget)


@app.route("/market/refresh", methods=["POST"])
def market_refresh():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    generate_market(user_id)
    return redirect("/market")


@app.route("/market/buy/<int:market_id>", methods=["POST"])
def market_buy(market_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    item = db.session.get(MarketPlayer, market_id)
    finance = get_finance(user_id)
    squad_size = Player.query.filter_by(user_id=user_id).count()
    if (item and item.user_id == user_id
            and finance.budget >= item.value and squad_size < 30):
        db.session.add(Player(
            user_id=user_id, name=item.name, position=item.position,
            rating=item.rating, age=item.age, pace=item.pace,
            shooting=item.shooting, passing=item.passing,
            defending=item.defending, physical=item.physical,
            value=item.value, wage=item.wage,
            contract_years=item.contract_years,
            fitness=item.fitness, morale=item.morale))
        finance.budget -= item.value
        db.session.delete(item)
        db.session.commit()
    return redirect("/market")


@app.route("/sell/<int:player_id>", methods=["POST"])
def sell(player_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/login")
    player = db.session.get(Player, player_id)
    if player and player.user_id == user_id:
        if Player.query.filter_by(user_id=user_id).count() > 11:
            get_finance(user_id).budget += int(player.value * 0.8)
            db.session.delete(player)
            db.session.commit()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)