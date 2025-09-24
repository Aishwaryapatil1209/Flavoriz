from flask import Flask, render_template, jsonify, request, redirect, url_for
import json
import os
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

RECIPE_FILE = "new_dish.json"
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'images')
ALLOWED_EXTENSIONS = {'jpg'}


app.config['VIDEO_FOLDER'] = os.path.join(app.root_path, 'static', 'videos')

# Ye ensure karega ki folders exist kare
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['VIDEO_FOLDER'], exist_ok=True)

# ---------- Load Recipes ----------
def load_recipes():
    if not os.path.exists(RECIPE_FILE):
        return {}
    with open(RECIPE_FILE, "r") as f:
        return json.load(f)

# ---------- Routes ----------
@app.route("/")
def home():
    recipes = load_recipes()
    return render_template("index.html", recipes=recipes)

@app.route("/recipe/<name>")
def recipe_detail(name):
    recipes = load_recipes()
    recipe = recipes.get(name)
    if not recipe:
        return "Recipe not found", 404
    return render_template("recipe.html", name=name, recipe=recipe)
@app.route("/api/recipes")
def api_recipes():
    return jsonify(load_recipes())

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# @app.route('/add-recipe', methods=['GET', 'POST'])
# def add_recipe():
#     if request.method == 'POST':
#         recipe_name = request.form['recipe_name'].strip()

#         # --- Save image if uploaded ---
#         image_filename = None
#         if 'dish_image' in request.files:
#             image = request.files['dish_image']
#             if image:
#                 ext = image.filename.rsplit('.', 1)[1].lower()
#                 if ext != "jpg":  
#                     # ❌ Only jpg allowed
#                     return render_template(
#                         "add_recipe.html",
#                         error_message="❌ Only .jpg images are allowed!"
#                     )
#                 image_filename = secure_filename(recipe_name.lower().replace(" ", "_") + f".{ext}")
#                 image.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))

#         # --- Load existing recipes ---
#         if os.path.exists(RECIPE_FILE):
#             with open(RECIPE_FILE, "r") as f:
#                 recipes = json.load(f)
#         else:
#             recipes = {}

#         # --- Save recipe details ---
#         recipes[recipe_name] = {
#             "appliance": request.form.get("appliance"),
#             "cuisine": request.form.get("cuisine"),
#             "filters": request.form.getlist("filters"),
#             "ingredients": [
#                 {"name": n, "quantity": q}
#                 for n, q in zip(
#                     request.form.getlist("ingredient_name[]"),
#                     request.form.getlist("ingredient_quantity[]")
#                 )
#             ],
#             "substitutes": {
#                 o: a.split(",") for o, a in zip(
#                     request.form.getlist("substitute_original[]"),
#                     request.form.getlist("substitute_alternatives[]")
#                 ) if o
#             },
#             "process": [
#                 {"step": d, "time": t, "flame": f}
#                 for d, t, f in zip(
#                     request.form.getlist("step_description[]"),
#                     request.form.getlist("step_time[]"),
#                     request.form.getlist("step_flame[]")
#                 ) if d
#             ],
#             "image": image_filename
#         }

#         with open(RECIPE_FILE, "w") as f:
#             json.dump(recipes, f, indent=4)

#         return redirect(url_for("home"))  # ✅ go back to homepage

#     # If GET request or error
#     return render_template("add_recipe.html")
@app.route('/add-recipe', methods=['GET', 'POST'])
def add_recipe():
    if request.method == 'POST':
        recipe_name = request.form['recipe_name'].strip()

        # --- Save image if uploaded ---
        image_filename = None
        if 'dish_image' in request.files:
            image = request.files['dish_image']
            if image:
                ext = image.filename.rsplit('.', 1)[1].lower()
                if ext != "jpg":  
                    return render_template("add_recipe.html", error_message="❌ Only .jpg images are allowed!")
                image_filename = secure_filename(recipe_name.lower().replace(" ", "_") + f".{ext}")
                image.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))

        # --- Save video if uploaded ---
        video_filename = None
        if 'dish_video' in request.files:
            video = request.files['dish_video']
            if video and video.filename != "":
                ext = video.filename.rsplit('.', 1)[1].lower()
                if ext not in ["mp4", "webm", "ogg"]:
                    return render_template("add_recipe.html", error_message="❌ Only .mp4, .webm, or .ogg videos are allowed!")
                video_filename = secure_filename(recipe_name.lower().replace(" ", "_") + f".{ext}")
                video.save(os.path.join("static/videos", video_filename))

        # --- Load existing recipes ---
        if os.path.exists(RECIPE_FILE):
            with open(RECIPE_FILE, "r") as f:
                recipes = json.load(f)
        else:
            recipes = {}

        # --- Save recipe details ---
        recipes[recipe_name] = {
            "appliance": request.form.get("appliance"),
            "cuisine": request.form.get("cuisine"),
            "filters": request.form.getlist("filters"),
            "ingredients": [
                {"name": n, "quantity": q}
                for n, q in zip(
                    request.form.getlist("ingredient_name[]"),
                    request.form.getlist("ingredient_quantity[]")
                )
            ],
            "substitutes": {
                o: a.split(",") for o, a in zip(
                    request.form.getlist("substitute_original[]"),
                    request.form.getlist("substitute_alternatives[]")
                ) if o
            },
            "process": [
                {"step": d, "time": t, "flame": f}
                for d, t, f in zip(
                    request.form.getlist("step_description[]"),
                    request.form.getlist("step_time[]"),
                    request.form.getlist("step_flame[]")
                ) if d
            ],
            "image": image_filename,
            "video": video_filename   # ✅ add video info
        }

        with open(RECIPE_FILE, "w") as f:
            json.dump(recipes, f, indent=4)

        return redirect(url_for("home"))

    return render_template("add_recipe.html")

import pyttsx3

def speak(text):
    engine = pyttsx3.init()
    engine.setProperty("rate", 150)   # speech rate
    engine.say(text)
    engine.runAndWait()

@app.route("/speak-step", methods=["POST"])
def speak_step():
    data = request.get_json()
    text = data.get("text", "")
    if text:
        speak(text)   # tumhara pehle se defined voice function
    return jsonify({"status": "ok"})

@app.route('/contact')
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(debug=True)
