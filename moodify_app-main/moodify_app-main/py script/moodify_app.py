from pathlib import Path
import csv
import io
import secrets

import pandas as pd
from flask import Flask, render_template, send_file
from flask_bootstrap import Bootstrap
from flask_wtf import FlaskForm
from wtforms import SelectField
from wtforms.validators import DataRequired


ROOT = Path(__file__).resolve().parent.parent
app = Flask(__name__, template_folder=str(ROOT / "templates"), static_folder=str(ROOT / "static"))
Bootstrap(app)
app.config["SECRET_KEY"] = secrets.token_hex(32)


class MoodForm(FlaskForm):
    mood_options = [
        ("Excited", "excited"),
        ("Happy", "happy"),
        ("Calm", "calm"),
        ("Tired", "tired"),
        ("Bored", "bored"),
        ("Sad", "sad"),
        ("Nervous", "nervous"),
        ("Angry", "angry"),
        ("Stressed", "stressed")
    ]

    selected_mood = SelectField('Select Your Mood:', choices=mood_options, validators=[DataRequired()], id='selected_mood')


def get_recommendations(mood):
    tracks = pd.read_csv(ROOT / "input data" / "data_2_with_predicted_mood.csv")
    matches = tracks[tracks["predicted_mood"] == mood].head(10)
    return [(r.track_name, r.artists, str(getattr(r, "explicit", False)).lower() in {"true", "1"})
            for r in matches.itertuples()]


@app.route("/", methods=["GET", "POST"])
def index():
    form = MoodForm()
    rows = get_recommendations(form.selected_mood.data) if form.validate_on_submit() else None
    return render_template("index.html", form=form, recommended_tracks=rows)


@app.post("/download")
def download():
    form = MoodForm()
    if not form.validate_on_submit():
        return "Choose a valid mood.", 400
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["Title", "Artist"])
    for title, artist, _ in get_recommendations(form.selected_mood.data):
        writer.writerow([title, artist])
    return send_file(io.BytesIO(output.getvalue().encode("utf-8")), mimetype="text/csv",
                     as_attachment=True, download_name="moodify.csv")


if __name__ == "__main__":
    app.run(port=5001)
