"""Deterministic scoring engine for candidate profile evaluation."""

from app.models import (
    CandidateProfileRequest,
    SkillMatchLevel,
    LearningVelocity,
    RoleReadiness,
    FitCategory,
    ScoreBreakdown,
    ScoringBreakdownResponse
)
from dataclasses import dataclass


# Score limits
MAX_EXPERIENCE_POINTS = 25
MAX_PROJECTS_POINTS = 25
MAX_SKILL_POINTS = 20
MAX_VELOCITY_POINTS = 15
MAX_READINESS_POINTS = 15

# Discrete bucket mappings
EXPERIENCE_BUCKETS = {0: 0, 1: 10, 2: 18}
PROJECT_BUCKETS = {0: 0, 1: 8, 2: 15}

SKILL_MATCH_SCORES = {
    SkillMatchLevel.LOW: 5,
    SkillMatchLevel.MEDIUM: 12,
    SkillMatchLevel.HIGH: 20
}

LEARNING_VELOCITY_SCORES = {
    LearningVelocity.LOW: 5,
    LearningVelocity.MEDIUM: 10,
    LearningVelocity.HIGH: 15
}

ROLE_READINESS_SCORES = {
    RoleReadiness.NOT_READY: 0,
    RoleReadiness.PARTIALLY_READY: 8,
    RoleReadiness.READY: 15
}

# Fit category thresholds
FIT_THRESHOLD_POTENTIAL = 40
FIT_THRESHOLD_STRONG = 70


@dataclass
class EvaluationResult:
    """Holds complete evaluation output."""
    experience_score: int
    projects_score: int
    skill_score: int
    velocity_score: int
    readiness_score: int
    total_score: int
    fit_category: FitCategory
    explanation: str
    scoring_breakdown: ScoringBreakdownResponse


class ScoringEngine:
    """Applies discrete bucket scoring rules to candidate profiles."""

    @staticmethod
    def calculate_experience_score(years: int) -> int:
        """Map years to score: 0→0, 1→10, 2→18, 3+→25."""
        if years <= 0:
            return 0
        elif years == 1:
            return 10
        elif years == 2:
            return 18
        return MAX_EXPERIENCE_POINTS

    @staticmethod
    def calculate_projects_score(num_projects: int) -> int:
        """Map projects to score: 0→0, 1→8, 2→15, 3+→25."""
        if num_projects <= 0:
            return 0
        elif num_projects == 1:
            return 8
        elif num_projects == 2:
            return 15
        return MAX_PROJECTS_POINTS

    @staticmethod
    def calculate_skill_score(skill_match: SkillMatchLevel) -> int:
        return SKILL_MATCH_SCORES[skill_match]

    @staticmethod
    def calculate_velocity_score(learning_velocity: LearningVelocity) -> int:
        return LEARNING_VELOCITY_SCORES[learning_velocity]

    @staticmethod
    def calculate_readiness_score(role_readiness: RoleReadiness) -> int:
        return ROLE_READINESS_SCORES[role_readiness]

    @staticmethod
    def determine_fit_category(total_score: int) -> FitCategory:
        """0-39: Not Ready, 40-69: Potential Fit, 70-100: Strong Fit."""
        if total_score < FIT_THRESHOLD_POTENTIAL:
            return FitCategory.NOT_READY
        elif total_score < FIT_THRESHOLD_STRONG:
            return FitCategory.POTENTIAL_FIT
        return FitCategory.STRONG_FIT

    @staticmethod
    def generate_explanation(
        profile: CandidateProfileRequest,
        exp_score: int,
        proj_score: int,
        skill_score: int,
        vel_score: int,
        ready_score: int,
        total_score: int,
        fit_category: FitCategory
    ) -> str:
        """Build human-readable score breakdown."""
        lines = [
            f"Experience ({profile.years_experience} years): {exp_score}/{MAX_EXPERIENCE_POINTS} points",
            f"Projects ({profile.num_projects} completed): {proj_score}/{MAX_PROJECTS_POINTS} points",
            f"Skill Match ({profile.skill_match.value}): {skill_score}/{MAX_SKILL_POINTS} points",
            f"Learning Velocity ({profile.learning_velocity.value}): {vel_score}/{MAX_VELOCITY_POINTS} points",
            f"Role Readiness ({profile.role_readiness.value}): {ready_score}/{MAX_READINESS_POINTS} points",
            "",
            f"Total Score: {total_score}/100 → {fit_category.value}"
        ]
        return "\n".join(lines)

    def evaluate(self, profile: CandidateProfileRequest) -> EvaluationResult:
        """Run full evaluation and return structured result."""
        exp_score = self.calculate_experience_score(profile.years_experience)
        proj_score = self.calculate_projects_score(profile.num_projects)
        skill_score = self.calculate_skill_score(profile.skill_match)
        vel_score = self.calculate_velocity_score(profile.learning_velocity)
        ready_score = self.calculate_readiness_score(profile.role_readiness)

        total_score = exp_score + proj_score + skill_score + vel_score + ready_score
        fit_category = self.determine_fit_category(total_score)

        explanation = self.generate_explanation(
            profile, exp_score, proj_score, skill_score,
            vel_score, ready_score, total_score, fit_category
        )

        scoring_breakdown = ScoringBreakdownResponse(
            experience=ScoreBreakdown(
                value=profile.years_experience,
                score=exp_score,
                max_score=MAX_EXPERIENCE_POINTS
            ),
            projects=ScoreBreakdown(
                value=profile.num_projects,
                score=proj_score,
                max_score=MAX_PROJECTS_POINTS
            ),
            skill_match=ScoreBreakdown(
                value=profile.skill_match.value,
                score=skill_score,
                max_score=MAX_SKILL_POINTS
            ),
            learning_velocity=ScoreBreakdown(
                value=profile.learning_velocity.value,
                score=vel_score,
                max_score=MAX_VELOCITY_POINTS
            ),
            role_readiness=ScoreBreakdown(
                value=profile.role_readiness.value,
                score=ready_score,
                max_score=MAX_READINESS_POINTS
            )
        )

        return EvaluationResult(
            experience_score=exp_score,
            projects_score=proj_score,
            skill_score=skill_score,
            velocity_score=vel_score,
            readiness_score=ready_score,
            total_score=total_score,
            fit_category=fit_category,
            explanation=explanation,
            scoring_breakdown=scoring_breakdown
        )


scoring_engine = ScoringEngine()
