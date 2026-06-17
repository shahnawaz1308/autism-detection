import sqlite3

DB_NAME = "autism.db"

def save_assessment(
    child_name,
    age,
    manual_score,
    ml_risk,
    final_risk,
    eye_contact,
    movement_score,
    face_presence,
    attention_level,
    reasons,
    suggestions
):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO assessments (
        child_name,
        age,
        manual_score,
        ml_risk,
        final_risk,
        eye_contact,
        movement_score,
        face_presence,
        attention_level,
        reasons,
        suggestions
    )
    VALUES (?,?,?,?,?,?,?,?,?,?,?)
    """, (
        child_name,
        age,
        manual_score,
        ml_risk,
        final_risk,
        eye_contact,
        movement_score,
        face_presence,
        attention_level,
        reasons,
        suggestions
    ))

    conn.commit()
    conn.close()