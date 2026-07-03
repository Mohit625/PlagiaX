from sqlalchemy.orm import Session

from app.database.models import Comparison, Report, Rewrite, Submission


def create_submission(db: Session, language: str, code: str, filename: str | None = None) -> Submission:
    submission = Submission(language=language, code=code, filename=filename)
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission


def get_submission(db: Session, submission_id: str) -> Submission | None:
    return db.get(Submission, submission_id)


def create_comparison(
    db: Session,
    submission_a_id: str,
    submission_b_id: str,
    token_similarity: float,
    ast_similarity: float,
    final_score: float,
    risk: str,
    raw_report: dict,
) -> Comparison:
    comparison = Comparison(
        submission_a_id=submission_a_id,
        submission_b_id=submission_b_id,
        token_similarity=token_similarity,
        ast_similarity=ast_similarity,
        final_score=final_score,
        risk=risk,
        raw_report=raw_report,
    )
    db.add(comparison)
    db.commit()
    db.refresh(comparison)
    return comparison


def create_rewrite(
    db: Session,
    submission_id: str,
    rewritten_code: str,
    success: bool,
    plagiarism_score: float | None,
    attempts: list,
) -> Rewrite:
    rewrite = Rewrite(
        submission_id=submission_id,
        rewritten_code=rewritten_code,
        success=success,
        plagiarism_score=plagiarism_score,
        attempts=attempts,
    )
    db.add(rewrite)
    db.commit()
    db.refresh(rewrite)
    return rewrite


def create_report(
    db: Session,
    report_json: dict,
    comparison_id: str | None = None,
    rewrite_id: str | None = None,
) -> Report:
    report = Report(comparison_id=comparison_id, rewrite_id=rewrite_id, report_json=report_json)
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
