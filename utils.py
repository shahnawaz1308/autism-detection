positive_questions = [3,4,5,8,9,10,17,18,19] 

def calculate_score(answers):
    score = 0

    for i,val in enumerate(answers):
        if i in positive_questions:
            val = 4-val

            score += val

    return score

def get_risk(score):
    if score <25:
        return "low risk"
    elif score<35:
        return "moderate risk"
    else:
        return "high risk"
    
    