"""Database CRUD operations for evaluations."""

from sqlalchemy.orm import Session
from app.models import EvaluationDB, CandidateProfileRequest
from app.scoring_engine import EvaluationResult
from typing import Optional


def create_evaluation(
    db: Session,
    profile: CandidateProfileRequest,
    result: EvaluationResult
) -> EvaluationDB:
    """Persist a new evaluation record."""
    db_evaluation = EvaluationDB(
        years_experience=profile.years_experience,
        num_projects=profile.num_projects,
        skill_match=profile.skill_match.value,
        learning_velocity=profile.learning_velocity.value,
        role_readiness=profile.role_readiness.value,
        experience_score=result.experience_score,
        projects_score=result.projects_score,
        skill_score=result.skill_score,
        velocity_score=result.velocity_score,
        readiness_score=result.readiness_score,
        total_score=result.total_score,
        fit_category=result.fit_category.value,
        explanation=result.explanation
    )

    db.add(db_evaluation)
    db.commit()
    db.refresh(db_evaluation)

    return db_evaluation


def get_evaluation(db: Session, evaluation_id: int) -> Optional[EvaluationDB]:
    """Retrieve evaluation by ID."""
    return db.query(EvaluationDB).filter(EvaluationDB.id == evaluation_id).first()


def get_all_evaluations(db: Session, skip: int = 0, limit: int = 100) -> list[EvaluationDB]:
    """Retrieve evaluations with pagination."""
    return db.query(EvaluationDB).offset(skip).limit(limit).all()
