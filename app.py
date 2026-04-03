from flask import Flask, jsonify, render_template, send_from_directory
from flask_cors import CORS
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

BASE_PATH = r"D:\A_PRICOL\digital_twin_sample"
FILE_PATH = os.path.join(BASE_PATH, "process_data.xlsx")

@app.route("/")
def home():
    return render_template("dashboard.html")

@app.route("/data")
def get_data():
    try:
        df = pd.read_excel(FILE_PATH, engine="openpyxl")
        df = df.fillna("")
        return jsonify(df.to_dict(orient="records"))
    except Exception as e:
        print("ERROR:", e)
        return jsonify([])

# 🔥 Serve logo
@app.route("/pricol_logo.png")
def logo():
    return send_from_directory(BASE_PATH, "pricol_logo.png")

if __name__ == "__main__":
    app.run()