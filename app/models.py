"""Request/response schemas and ORM models."""

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func

from app.database import Base


class SkillMatchLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class LearningVelocity(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class RoleReadiness(str, Enum):
    NOT_READY = "Not Ready"
    PARTIALLY_READY = "Partially Ready"
    READY = "Ready"


class FitCategory(str, Enum):
    NOT_READY = "Not Ready"
    POTENTIAL_FIT = "Potential Fit"
    STRONG_FIT = "Strong Fit"


class EvaluationDB(Base):
    """Stores evaluation inputs, scores, and results."""
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    years_experience = Column(Integer, nullable=False)
    num_projects = Column(Integer, nullable=False)
    skill_match = Column(String(10), nullable=False)
    learning_velocity = Column(String(10), nullable=False)
    role_readiness = Column(String(20), nullable=False)
    experience_score = Column(Integer, nullable=False)
    projects_score = Column(Integer, nullable=False)
    skill_score = Column(Integer, nullable=False)
    velocity_score = Column(Integer, nullable=False)
    readiness_score = Column(Integer, nullable=False)
    total_score = Column(Integer, nullable=False)
    fit_category = Column(String(20), nullable=False)
    explanation = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class CandidateProfileRequest(BaseModel):
    """Input schema for candidate evaluation."""
    years_experience: int = Field(..., ge=0, description="Years of experience")
    num_projects: int = Field(..., ge=0, description="Relevant projects completed")
    skill_match: SkillMatchLevel = Field(..., description="Skill match level")
    learning_velocity: LearningVelocity = Field(..., description="Learning velocity")
    role_readiness: RoleReadiness = Field(..., description="Role readiness level")

    @field_validator('years_experience', 'num_projects')
    @classmethod
    def validate_non_negative(cls, v: int, info) -> int:
        if v < 0:
            raise ValueError(f'{info.field_name} must be non-negative')
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "years_experience": 2,
                "num_projects": 3,
                "skill_match": "High",
                "learning_velocity": "Medium",
                "role_readiness": "Partially Ready"
            }
        }


class ScoreBreakdown(BaseModel):
    """Single score component."""
    value: int | str
    score: int
    max_score: int


class ScoringBreakdownResponse(BaseModel):
    """All score components."""
    experience: ScoreBreakdown
    projects: ScoreBreakdown
    skill_match: ScoreBreakdown
    learning_velocity: ScoreBreakdown
    role_readiness: ScoreBreakdown


class EvaluationResponse(BaseModel):
    """Evaluation result returned to client."""
    evaluation_id: int
    total_score: int = Field(..., ge=0, le=100)
    fit_category: FitCategory
    scoring_breakdown: ScoringBreakdownResponse
    explanation: str

    class Config:
        from_attributes = True


class EvaluationDetailResponse(BaseModel):
    """Full evaluation with original inputs."""
    evaluation_id: int
    inputs: CandidateProfileRequest
    total_score: int
    fit_category: FitCategory
    scoring_breakdown: ScoringBreakdownResponse
    explanation: str
    created_at: datetime

    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    """Error response format."""
    detail: str
    error_code: Optional[str] = None
