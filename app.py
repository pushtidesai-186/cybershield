from flask import Flask, render_template, request
import joblib
import os

# FLASK APP INITIALIZATION

app = Flask(__name__)

# LOAD MODEL & VECTORIZER

MODEL_PATH = "model/cybershield_model_v2.pkl"
VECTORIZER_PATH = "model/cybershield_vectorizer_v2.pkl"

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)

# HOME ROUTE

@app.route('/')
def home():
    return render_template('index.html')

# PREDICTION ROUTE

@app.route('/predict', methods=['POST'])
def predict():
    try:
        text = request.form['text']

        # 1️⃣ Empty input validation
        if text.strip() == "":
            return render_template('index.html', result="Please enter valid input")

        # 2️⃣ Length validation
        if len(text) > 1000:
            return render_template('index.html', result="Input too long")

        # 3️⃣ Trusted domain whitelist (Hybrid Rule-Based Logic)
        trusted_domains = [
            "google.com",
            "wikipedia.org",
            "github.com",
            "microsoft.com",
            "apple.com",
            "amazon.in",
            "python.org",
            "india.gov.in",
            "isro.gov.in"
        ]

        # 4️⃣ URL handling
        if text.startswith("http") or "www." in text:
            for domain in trusted_domains:
                if domain in text.lower():
                    return render_template('index.html', result="Safe")
            return render_template('index.html', result="Suspicious")

        # 5️⃣ ML-based text classification
        text = text.lower()
        features = vectorizer.transform([text])
        prediction = int(model.predict(features)[0])

        label_map = {
            0: "Safe",
            1: "Suspicious",
            2: "Fraudulent"
        }

        result = label_map.get(prediction, "Unknown")

        return render_template('index.html', result=result)

    except Exception:
        return render_template('index.html', result="Error processing input")

# RUN SERVER (LOCAL + CLOUD)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port, debug=False)
