# web/app.py
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import (
    Flask, render_template, request, jsonify,
    session, redirect, url_for
)

# Quantum logic
from circuits.multi_vote import (
    simulate_voting_multi,
    detect_tamper_multi
)

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "quantum-secret-key"

# --------------------------------------------------
# DEMO USERS (LOGIN)
# --------------------------------------------------
USERS = {
    "voter1": "vote123",
    "voter2": "vote1234",
    "voter3": "vote12345",
    "voter4": "vote123456",
    "voter5": "vote1234567"
}

# --------------------------------------------------
# IN-MEMORY STORAGE (DEMO ONLY)
# --------------------------------------------------
COLLECTED_VOTES = []     # stores candidate indices
VOTERS_VOTED = set()     # prevent double voting


# --------------------------------------------------
# LOGIN
# --------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username in USERS and USERS[username] == password:
            session["user"] = username
            return redirect(url_for("index"))

        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


# --------------------------------------------------
# MAIN PAGE (VOTING UI)
# --------------------------------------------------
@app.route("/")
def index():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("index.html", user=session["user"])


# --------------------------------------------------
# SUBMIT SINGLE VOTE (ONE USER = ONE VOTE)
# --------------------------------------------------
@app.route("/submit_vote", methods=["POST"])
def submit_vote():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    payload = request.get_json() or {}

    vote = payload.get("vote")
    num_candidates = payload.get("num_candidates")

    # Validation
    try:
        vote = int(vote)
        num_candidates = int(num_candidates)
    except Exception:
        return jsonify({"error": "Invalid vote value"}), 400

    if vote < 0 or vote >= num_candidates:
        return jsonify({"error": "Vote out of range"}), 400

    voter = session["user"]

    if voter in VOTERS_VOTED:
        return jsonify({"error": "You have already voted"}), 400

    # ✅ Store vote
    COLLECTED_VOTES.append(vote)
    VOTERS_VOTED.add(voter)

    print("VOTE STORED:", voter, "->", vote)
    print("ALL VOTES:", COLLECTED_VOTES)

    return jsonify({
        "status": "Vote recorded successfully"
    })


# --------------------------------------------------
# END VOTING + RUN QUANTUM SIMULATION
# --------------------------------------------------
@app.route("/end_voting", methods=["POST"])
def end_voting():

    if len(COLLECTED_VOTES) == 0:
        return "<h3>No votes cast yet.</h3>"

    num_candidates = max(COLLECTED_VOTES) + 1

    results = simulate_voting_multi(
        votes=COLLECTED_VOTES,
        num_candidates=num_candidates,
        tamper_index=None,   # automatic detection
        shots=1024
    )

    tamper_flag, details = detect_tamper_multi(results)

    tally = {}
    for d in details:
        c = d["measured_candidate"]
        tally[c] = tally.get(c, 0) + 1

    total_votes = sum(tally.values())
    percentages = {
        c: round((count / total_votes) * 100, 2)
        for c, count in tally.items()
    }

    return render_template(
        "results.html",
        tally=tally,
        percentages=percentages,
        details=details,
        tamper_detected=tamper_flag
    )


# --------------------------------------------------
# RUN SERVER
# --------------------------------------------------
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)