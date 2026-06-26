
from flask import Flask, render_template, request, redirect, url_for, session, flash
import pickle
import pandas as pd
import re
import os

app = Flask(__name__)
app.secret_key = "movie_secret_key"

# -------------------------
# Load ML Files
# -------------------------

movies = pickle.load(open("movie_list.pkl", "rb"))
similarity = pickle.load(open("similarity.pkl", "rb"))

# -------------------------
# Create users.csv
# -------------------------

if not os.path.exists("users.csv"):
    df = pd.DataFrame(columns=["username","password"])
    df.to_csv("users.csv", index=False)

# -------------------------
# Password Validation
# -------------------------

def valid_password(password):

    if len(password) < 6:
        return False

    if not re.search("[A-Z]", password):
        return False

    if not re.search("[0-9]", password):
        return False

    if not re.search("[@#$%^&*!]", password):
        return False

    return True

# -------------------------
# Recommendation Function
# -------------------------

def recommend(movie):

    movie_index = movies[movies["title"] == movie].index[0]

    distances = similarity[movie_index]

    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x:x[1]
    )[1:6]

    recommended=[]

    for i in movie_list:

        recommended.append(
            movies.iloc[i[0]].title
        )

    return recommended

# -------------------------
# Login Page
# -------------------------

@app.route("/")
def login():

    if "user" in session:
        return redirect(url_for("home"))

    return render_template("login.html")

# -------------------------
# Signup Page
# -------------------------

@app.route("/signup")
def signup():

    return render_template("signup.html")

# -------------------------
# Register User
# -------------------------

@app.route("/register", methods=["POST"])
def register():

    username=request.form["username"]

    password=request.form["password"]

    confirm=request.form["confirm_password"]

    if password!=confirm:

        flash("Passwords do not match")

        return redirect(url_for("signup"))

    if not valid_password(password):

        flash("Password is too weak")

        return redirect(url_for("signup"))

    users=pd.read_csv("users.csv")

    if username in users["username"].values:

        flash("Username already exists")

        return redirect(url_for("signup"))

    new_user=pd.DataFrame({
        "username":[username],
        "password":[password]
    })

    users=pd.concat([users,new_user],ignore_index=True)

    users.to_csv("users.csv",index=False)

    flash("Account Created Successfully")

    return redirect(url_for("login"))
# -------------------------
# Login Authentication
# -------------------------

@app.route("/login", methods=["POST"])
def login_user():

    username = request.form["username"]
    password = request.form["password"]

    users = pd.read_csv("users.csv")

    user = users[
        (users["username"] == username) &
        (users["password"] == password)
    ]

    if not user.empty:

        session["user"] = username

        return redirect(url_for("home"))

    flash("Invalid Username or Password")

    return redirect(url_for("login"))


# -------------------------
# Home Page
# -------------------------

@app.route("/home")
def home():

    if "user" not in session:
        return redirect(url_for("login"))

    movie_names = movies["title"].values

    return render_template(
        "home.html",
        username=session["user"],
        movie_list=movie_names
    )


# -------------------------
# Recommendation Page
# -------------------------

@app.route("/recommend", methods=["POST"])
def recommendation():

    if "user" not in session:
        return redirect(url_for("login"))

    selected_movie = request.form["movie"]

    recommended_movies = recommend(selected_movie)

    return render_template(
        "recommendations.html",
        username=session["user"],
        selected_movie=selected_movie,
        movie_names=recommended_movies
    )


# -------------------------
# Logout
# -------------------------

@app.route("/logout")
def logout():

    session.clear()

    flash("Logged Out Successfully")

    return redirect(url_for("login"))


# -------------------------
# Run Application
# -------------------------

if __name__ == "__main__":
    app.run(debug=True)

