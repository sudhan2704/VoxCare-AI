from sqlalchemy.orm import Session

from app.models.call import Call
from app.models.analysis import CallAnalysis

from app.services.local_analysis import (
    analyze_call as analyze_transcript
)


class CallNotFoundError(Exception):
    pass


def create_call_analysis(
    db: Session,
    call_id: int
) -> CallAnalysis:

    # Step 1: Retrieve the call
    call = db.query(Call).filter(
        Call.id == call_id
    ).first()

    if not call:
        raise CallNotFoundError

    # Step 2: Analyse the transcript
    analysis_result = analyze_transcript(
        call.transcript
    )

    # Step 3: Create analysis record
    new_analysis = CallAnalysis(
        call_id=call.id,
        **analysis_result
    )

    # Step 4: Save analysis
    try:
        db.add(new_analysis)
        db.commit()
        db.refresh(new_analysis)

    except Exception:
        db.rollback()
        raise

    return new_analysis