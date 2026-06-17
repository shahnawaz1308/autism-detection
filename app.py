from flask import Flask, render_template, request, session
import joblib
import os
import sqlite3

from db_utils import save_assessment
from utils import calculate_score
from video_processor import process_video
from recommendations import generate_recommendations

app = Flask(__name__)
app.secret_key = "hybrid_system_secure_key"
app.config['UPLOAD_FOLDER'] = 'uploads'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Load ML model
try:
    model = joblib.load('model.pkl')
except FileNotFoundError:
    print("Error: model.pkl not found. Please run train_model.py first.")


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():

    try:
        child_name = request.form['child_name']
        age = int(request.form['age'])

        answers = [int(request.form[f'q{i}']) for i in range(1, 21)]

        session['child_name'] = child_name
        session['age'] = age
        session['answers'] = answers

    except (KeyError, ValueError):
        return "Error: Please ensure all questions are answered correctly.", 400

    # Score calculation
    score = calculate_score(answers)

    # Phase 1 Prediction
    video_placeholders = [0.5, 0.5, 0.5, 0.5]
    features = [age] + answers + video_placeholders

    prediction_numeric = model.predict([features])[0]

    risk_map = {
        0: "Low",
        1: "Moderate",
        2: "High"
    }

    ml_risk = risk_map.get(prediction_numeric, "Unknown")

    # Confidence
    prob = model.predict_proba([features])
    confidence_score = max(prob[0]) * 100

    if confidence_score > 75:
        confidence_level = f"High - {round(confidence_score, 2)}%"
    elif confidence_score > 50:
        confidence_level = f"Moderate - {round(confidence_score, 2)}%"
    else:
        confidence_level = f"Low - {round(confidence_score, 2)}%"

    # Hybrid Decision
    if ml_risk == "High" and score < 18:
        final_risk = "Moderate"
    elif ml_risk == "Low" and score > 28:
        final_risk = "Moderate"
    else:
        final_risk = ml_risk

    # Age Group
    if age < 24:
        age_group = "Toddler (6–24 months)"
    elif age <= 36:
        age_group = "Early Child (24–36 months)"
    else:
        age_group = "Child (36+ months)"

    # Reasons
    reasons = []

    if answers[0] < 2:
        reasons.append("Low consistency in maintaining eye contact")

    if answers[8] > 2:
        reasons.append("Signs of delayed speech development reported")

    if answers[15] > 2:
        reasons.append("Repetitive physical movements observed")

    if not reasons:
        reasons.append("No isolated severe markers; risk based on cumulative score")
    recommendation_list = generate_recommendations(reasons)
    # Suggestions
    if final_risk == "Low":
        suggestion = "Normal development. Continue regular observation."
        video_needed = False

    elif final_risk == "Moderate":
        suggestion = "Some markers detected. Please proceed to the Video Screening."
        video_needed = True

    else:
        suggestion = "Consult a specialist for a detailed clinical assessment."
        video_needed = True

    return render_template(
    'result.html',
    age_group=age_group,
    score=score,
    ml_risk=ml_risk,
    risk=final_risk,
    confidence_level=confidence_level,
    reasons=reasons,
    recommendation_list=recommendation_list,
    suggestion=suggestion,
    video_needed=video_needed
)


@app.route('/upload_video', methods=['POST'])
def upload_video():

    if 'video' not in request.files:
        return "No video uploaded", 400

    video_file = request.files['video']

    if video_file.filename == '':
        return "No selected file", 400

    filepath = os.path.join(
        app.config['UPLOAD_FOLDER'],
        video_file.filename
    )

    video_file.save(filepath)

    # Process Video
    cv_metrics = process_video(filepath)
    child_name = session.get('child_name')
    age = session.get('age')
    answers = session.get('answers')

    if age is None or answers is None:
        return "Session expired. Please restart the assessment.", 400

    # Final Prediction
    final_features = [age] + answers + cv_metrics

    final_prediction = model.predict([final_features])[0]

    risk_map = {
        0: "Low",
        1: "Moderate",
        2: "High"
    }

    final_risk = risk_map.get(final_prediction, "Unknown")

    # Save to Database
    score = calculate_score(answers)

    save_assessment(
        child_name= child_name,
        age=age,
        manual_score=score,
        ml_risk="Pending",
        final_risk=final_risk,
        eye_contact=cv_metrics[0],
        movement_score=cv_metrics[1],
        face_presence=cv_metrics[2],
        attention_level=cv_metrics[3],
        reasons="Video assessment completed",
        suggestions="Consult generated report for detailed guidance"
    )

    # Delete uploaded file
    if os.path.exists(filepath):
        os.remove(filepath)

    return render_template(
        'final_report.html',
        risk=final_risk,
        cv_metrics=cv_metrics
    )


@app.route('/records')
def records():

    conn = sqlite3.connect('autism.db')
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM assessments
        ORDER BY assessment_date DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return render_template(
        'records.html',
        records=records
    )


if __name__ == '__main__':
    app.run(debug=True)