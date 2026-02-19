from flask import Flask, render_template, request
import joblib

# =========================
# FLASK APP INITIALIZATION
# =========================
app = Flask(__name__)

# =========================
# LOAD MODEL & VECTORIZER
# =========================
MODEL_PATH = "model/cybershield_model_v2.pkl"
VECTORIZER_PATH = "model/cybershield_vectorizer_v2.pkl"

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)

# =========================
# ROUTES
# =========================
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        text = request.form['text']

        if text.strip() == "":
            return render_template('index.html', result="Please enter valid input")

        if len(text) > 1000:
            return render_template('index.html', result="Input too long")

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

        if text.startswith("http") or "www." in text:
            for domain in trusted_domains:
                if domain in text.lower():
                    return render_template('index.html', result="Safe")
            return render_template('index.html', result="Suspicious")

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

# =========================
# RUN SERVER
# =========================
if __name__ == "__main__":
    app.run(debug=True)
