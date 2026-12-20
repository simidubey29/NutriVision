def predict_revision(difficulty, study_minutes, revision_count, days_since_study, quiz_score, confidence):
    """Transparent heuristic estimate; intentionally avoids pretending tiny demo data is a robust ML model."""
    duration_score=min(100, (study_minutes / 120) * 100)
    revision_score=min(100, revision_count * 12)
    difficulty_penalty={"Easy":0,"Medium":8,"Hard":16}.get(difficulty,8)
    confidence_score={"Very low":20,"Low":35,"Medium":55,"High":75,"Very high":90}.get(confidence,55)
    # Recent study and self-test results contribute to an explainable planning estimate.
    elapsed_penalty=min(35, max(0,days_since_study)*5)
    raw=(duration_score*0.20)+(revision_score*0.20)+(quiz_score*0.40)+(confidence_score*0.20)-difficulty_penalty-elapsed_penalty
    memory=max(0,min(100,raw))
    if memory>=80:
        level="Strong"
        interval=7
        advice="Your recall indicators look strong. Schedule a short review in about one week."
    elif memory>=60:
        level="Good"
        interval=3
        advice="Your recall indicators look good. Revise this topic again in about three days."
    elif memory>=40:
        level="Moderate"
        interval=1
        advice="Plan a focused revision tomorrow and test yourself without notes."
    else:
        level="Needs attention"
        interval=0
        advice="Revise this topic today using active recall and a few practice questions."
    routine=[
        "Spend 5 minutes recalling the main ideas without notes.",
        "Review only the points you could not remember.",
        "Solve a few practice questions or explain the topic aloud.",
        "Record your quiz score after the revision."
    ]
    return {"memory_percent":round(memory,1),"level":level,"interval_days":interval,"advice":advice,"routine":routine}
