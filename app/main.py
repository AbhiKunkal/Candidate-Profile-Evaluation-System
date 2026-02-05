"""FastAPI application for candidate profile evaluation."""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import engine, get_db, Base
from app.models import (
    CandidateProfileRequest,
    EvaluationResponse,
    EvaluationDetailResponse,
    ErrorResponse,
    FitCategory,
    SkillMatchLevel,
    LearningVelocity,
    RoleReadiness,
    ScoreBreakdown,
    ScoringBreakdownResponse
)
from app.scoring_engine import scoring_engine
from app import crud

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Candidate Profile Evaluation System",
    description="Deterministic scoring with explainable results.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


@app.get("/", tags=["Health"])
async def root():
    """Health check."""
    return {
        "status": "healthy",
        "service": "Candidate Profile Evaluation System",
        "version": "1.0.0"
    }


@app.post(
    "/evaluate",
    response_model=EvaluationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Evaluation"],
    responses={
        201: {"description": "Evaluation created"},
        422: {"model": ErrorResponse, "description": "Validation error"}
    }
)
async def evaluate_candidate(
    profile: CandidateProfileRequest,
    db: Session = Depends(get_db)
):
    """Submit candidate profile for evaluation."""
    result = scoring_engine.evaluate(profile)
    db_evaluation = crud.create_evaluation(db, profile, result)

    return EvaluationResponse(
        evaluation_id=db_evaluation.id,
        total_score=result.total_score,
        fit_category=result.fit_category,
        scoring_breakdown=result.scoring_breakdown,
        explanation=result.explanation
    )


@app.get(
    "/evaluations/{evaluation_id}",
    response_model=EvaluationDetailResponse,
    tags=["Evaluation"],
    responses={
        200: {"description": "Evaluation retrieved"},
        404: {"model": ErrorResponse, "description": "Not found"}
    }
)
async def get_evaluation(
    evaluation_id: int,
    db: Session = Depends(get_db)
):
    """Fetch stored evaluation by ID."""
    db_evaluation = crud.get_evaluation(db, evaluation_id)

    if db_evaluation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Evaluation with ID {evaluation_id} not found"
        )

    inputs = CandidateProfileRequest(
        years_experience=db_evaluation.years_experience,
        num_projects=db_evaluation.num_projects,
        skill_match=SkillMatchLevel(db_evaluation.skill_match),
        learning_velocity=LearningVelocity(db_evaluation.learning_velocity),
        role_readiness=RoleReadiness(db_evaluation.role_readiness)
    )

    scoring_breakdown = ScoringBreakdownResponse(
        experience=ScoreBreakdown(
            value=db_evaluation.years_experience,
            score=db_evaluation.experience_score,
            max_score=25
        ),
        projects=ScoreBreakdown(
            value=db_evaluation.num_projects,
            score=db_evaluation.projects_score,
            max_score=25
        ),
        skill_match=ScoreBreakdown(
            value=db_evaluation.skill_match,
            score=db_evaluation.skill_score,
            max_score=20
        ),
        learning_velocity=ScoreBreakdown(
            value=db_evaluation.learning_velocity,
            score=db_evaluation.velocity_score,
            max_score=15
        ),
        role_readiness=ScoreBreakdown(
            value=db_evaluation.role_readiness,
            score=db_evaluation.readiness_score,
            max_score=15
        )
    )

    return EvaluationDetailResponse(
        evaluation_id=db_evaluation.id,
        inputs=inputs,
        total_score=db_evaluation.total_score,
        fit_category=FitCategory(db_evaluation.fit_category),
        scoring_breakdown=scoring_breakdown,
        explanation=db_evaluation.explanation,
        created_at=db_evaluation.created_at
    )


@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": str(exc), "error_code": "VALIDATION_ERROR"}
    )
