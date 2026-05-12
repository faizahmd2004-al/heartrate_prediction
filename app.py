from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pickle
import numpy as np
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
CORS(app)

# Load trained heart disease model
with open("heart_model.pkl", "rb") as file:
    model = pickle.load(file)

# MySQL connection function
def create_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",  # अपना MySQL password
            database="heartdb"  # database name
        )
        return conn
    except Error as e:
        print("Error connecting to MySQL", e)
        return None

# Home route to render HTML form
@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")

# API route for prediction
@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()

        features = [
            float(data["age"]),
            int(data["sex_male"]),
            float(data["cigsPerDay"]),
            float(data["totChol"]),
            float(data["sysBP"]),
            float(data["glucose"])
        ]

        features_array = np.array([features])
        prediction = model.predict(features_array)[0]

        # Insert data into MySQL
        conn = create_connection()
        if conn:
            cursor = conn.cursor()
            insert_query = """
            INSERT INTO heart_data (age, sex_male, cigsPerDay, totChol, sysBP, glucose, prediction)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(insert_query, features + [int(prediction)])
            conn.commit()
            cursor.close()
            conn.close()

        return jsonify({"heart_prediction": int(prediction)})

    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    app.run(debug=True, port=5000)

    
