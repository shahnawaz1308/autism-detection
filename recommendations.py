def generate_recommendations(reasons):

    recommendations = []

    for reason in reasons:

        if "eye contact" in reason.lower():
            recommendations.extend([
                "Mirror interaction exercises",
                "Peek-a-boo activities",
                "Name response practice",
                "Face-to-face storytelling"
            ])

        elif "speech" in reason.lower():
            recommendations.extend([
                "Picture naming activities",
                "Object identification games",
                "Daily communication practice",
                "Speech imitation exercises"
            ])

        elif "repetitive" in reason.lower():
            recommendations.extend([
                "Sensory play activities",
                "Building block games",
                "Guided movement exercises",
                "Interactive toy engagement"
            ])

        elif "attention" in reason.lower():
            recommendations.extend([
                "Color sorting games",
                "Object tracking activities",
                "Puzzle solving",
                "Memory card games"
            ])

    if len(recommendations) == 0:
        recommendations = [
            "Continue normal developmental monitoring",
            "Encourage social interaction",
            "Promote language-rich environments"
        ]

    return list(set(recommendations))