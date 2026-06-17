import pandas as pd
import numpy as np
import random


positive_questions = [0, 1, 2, 5, 6, 7, 10, 11, 12,19] 

def generate_hybrid_asd_dataset(num_rows=2000, filename='hybrid_asd_dataset.csv'):
    data = []
    
    print(f"Generating {num_rows} rows of correlated ASD data...")

    for _ in range(num_rows):
       
        age = random.randint(12, 48) # Age in months
        
        
        # 0: Low Risk, 1: Moderate Risk, 2: High Risk
        severity = random.choices([0, 1, 2], weights=[0.4, 0.3, 0.3])[0]
        
        # 3. Generate 20 Question Responses (0-4 scale)
        answers = []
        for i in range(20):
            if severity == 2: # High Risk Profile
                if i in positive_questions:
                    val = random.randint(0, 1) # Fails positive behaviors
                else:
                    val = random.randint(3, 4) # Shows negative behaviors
            
            elif severity == 1: # Moderate/Mixed Profile
                val = random.randint(1, 3) # Middle-ground responses
            
            else: # Low Risk Profile
                if i in positive_questions:
                    val = random.randint(3, 4) # Strong positive behaviors
                else:
                    val = random.randint(0, 1) # No negative behaviors
            
            answers.append(val)

        # 4. Generate Correlated Video Metrics (Phase 2 Features)
        if severity == 2:
            
            eye_contact = random.uniform(0.05, 0.30)
            movement = random.uniform(0.70, 0.98)
            face_pres = random.uniform(0.20, 0.50)
        elif severity == 1:
            
            eye_contact = random.uniform(0.31, 0.65)
            movement = random.uniform(0.30, 0.69)
            face_pres = random.uniform(0.51, 0.80)
        else:
            # Low Risk: High eye contact, low movement, steady face presence
            eye_contact = random.uniform(0.66, 0.98)
            movement = random.uniform(0.05, 0.29)
            face_pres = random.uniform(0.81, 1.0)
            
        # Derived Metric: Attention Level (Average of eye contact and face detection)
        attention = (eye_contact + face_pres) / 2

        # 5. Combine into a single feature vector
        # Total Features: Age (1) + Questions (20) + Video (4) = 25 Features
        row = [age] + answers + [eye_contact, movement, face_pres, attention, severity]
        data.append(row)

    # 6. Create DataFrame and Save
    column_names = ['Age'] + [f'Q{i+1}' for i in range(20)] + \
                   ['Eye_Contact_Ratio', 'Movement_Score', 'Face_Presence', 'Attention_Level', 'Label']
    
    df = pd.DataFrame(data, columns=column_names)
    df.to_csv(filename, index=False)
    
    print(f"Successfully created {filename} with 25 features.")
    print("Ready for training in train_model.py.")

if __name__ == "__main__":
    generate_hybrid_asd_dataset()