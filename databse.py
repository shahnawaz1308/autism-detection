import sqlite3

def init_db():
    conn = sqlite3.connect('autism.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS assessments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        child_name TEXT,
        age INTEGER,
        assessment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        manual_score INTEGER,
        ml_risk TEXT,
        final_risk TEXT,
        eye_contact REAL,
        movement_score REAL,
        face_presence REAL,
        attention_level REAL,
        reasons TEXT,
        suggestions TEXT
    )
    ''')

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database created successfully")