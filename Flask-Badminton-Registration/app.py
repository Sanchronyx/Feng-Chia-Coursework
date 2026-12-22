from flask import Flask, render_template, request

app = Flask(__name__)

COMPETITIONS = [
    "Singles",
    "Doubles",
    "Mixed Doubles",
]

REGISTRANTS = {}

@app.route("/")
def index():
    return render_template("index.html", competition=COMPETITIONS)

@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name")
    if not name:
        return render_template("error.html", message="Missing Name")
    competition = request.form.get("competition")
    if not competition:
        return render_template("error.html", message="Missing Sport")
    if competition not in COMPETITIONS:
        return render_template("error.html", message="Invalid Sport")
    
    REGISTRANTS[name] = competition
    
    return render_template("success.html")

@app.route("/registrants")
def registrants():
    return render_template("registrants.html", registrants=REGISTRANTS)