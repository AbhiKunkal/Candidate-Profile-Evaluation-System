"""
Scoring Engine Unit Tests

Tests for deterministic scoring logic using EXPLICIT DISCRETE BUCKETS.
"""

import pytest
from app.scoring_engine import ScoringEngine, scoring_engine
from app.models import (
    CandidateProfileRequest,
    SkillMatchLevel,
    LearningVelocity,
    RoleReadiness,
    FitCategory
)


class TestExperienceScoring:
    """Tests for experience score calculation using discrete buckets"""

    def test_zero_experience(self):
        """0 years → 0 points"""
        assert ScoringEngine.calculate_experience_score(0) == 0

    def test_one_year(self):
        """1 year → 10 points"""
        assert ScoringEngine.calculate_experience_score(1) == 10

    def test_two_years(self):
        """2 years → 18 points"""
        assert ScoringEngine.calculate_experience_score(2) == 18

    def test_three_years(self):
        """3 years → 25 points (max)"""
        assert ScoringEngine.calculate_experience_score(3) == 25

    def test_ten_years_capped(self):
        """10 years still gets max 25 points"""
        assert ScoringEngine.calculate_experience_score(10) == 25


class TestProjectsScoring:
    """Tests for projects score calculation using discrete buckets"""

    def test_zero_projects(self):
        """0 projects → 0 points"""
        assert ScoringEngine.calculate_projects_score(0) == 0

    def test_one_project(self):
        """1 project → 8 points"""
        assert ScoringEngine.calculate_projects_score(1) == 8

    def test_two_projects(self):
        """2 projects → 15 points"""
        assert ScoringEngine.calculate_projects_score(2) == 15

    def test_three_projects(self):
        """3 projects → 25 points (max)"""
        assert ScoringEngine.calculate_projects_score(3) == 25

    def test_hundred_projects_capped(self):
        """100 projects still gets max 25 points"""
        assert ScoringEngine.calculate_projects_score(100) == 25


class TestSkillMatchScoring:
    """Tests for skill match score calculation"""

    def test_low_skill(self):
        """Low → 5 points"""
        assert ScoringEngine.calculate_skill_score(SkillMatchLevel.LOW) == 5

    def test_medium_skill(self):
        """Medium → 12 points"""
        assert ScoringEngine.calculate_skill_score(SkillMatchLevel.MEDIUM) == 12

    def test_high_skill(self):
        """High → 20 points (max)"""
        assert ScoringEngine.calculate_skill_score(SkillMatchLevel.HIGH) == 20


class TestLearningVelocityScoring:
    """Tests for learning velocity score calculation"""

    def test_low_velocity(self):
        """Low → 5 points"""
        assert ScoringEngine.calculate_velocity_score(LearningVelocity.LOW) == 5

    def test_medium_velocity(self):
        """Medium → 10 points"""
        assert ScoringEngine.calculate_velocity_score(LearningVelocity.MEDIUM) == 10

    def test_high_velocity(self):
        """High → 15 points (max)"""
        assert ScoringEngine.calculate_velocity_score(LearningVelocity.HIGH) == 15


class TestRoleReadinessScoring:
    """Tests for role readiness score calculation"""

    def test_not_ready(self):
        """Not Ready → 0 points"""
        assert ScoringEngine.calculate_readiness_score(RoleReadiness.NOT_READY) == 0

    def test_partially_ready(self):
        """Partially Ready → 8 points"""
        assert ScoringEngine.calculate_readiness_score(RoleReadiness.PARTIALLY_READY) == 8

    def test_ready(self):
        """Ready → 15 points (max)"""
        assert ScoringEngine.calculate_readiness_score(RoleReadiness.READY) == 15


class TestFitCategoryDetermination:
    """Tests for fit category determination"""

    def test_not_ready_boundary_low(self):
        """Score 0 = Not Ready"""
        assert ScoringEngine.determine_fit_category(0) == FitCategory.NOT_READY

    def test_not_ready_boundary_high(self):
        """Score 39 = Not Ready (upper boundary)"""
        assert ScoringEngine.determine_fit_category(39) == FitCategory.NOT_READY

    def test_potential_fit_boundary_low(self):
        """Score 40 = Potential Fit (lower boundary)"""
        assert ScoringEngine.determine_fit_category(40) == FitCategory.POTENTIAL_FIT

    def test_potential_fit_boundary_high(self):
        """Score 69 = Potential Fit (upper boundary)"""
        assert ScoringEngine.determine_fit_category(69) == FitCategory.POTENTIAL_FIT

    def test_strong_fit_boundary_low(self):
        """Score 70 = Strong Fit (lower boundary)"""
        assert ScoringEngine.determine_fit_category(70) == FitCategory.STRONG_FIT

    def test_strong_fit_max(self):
        """Score 100 = Strong Fit"""
        assert ScoringEngine.determine_fit_category(100) == FitCategory.STRONG_FIT


class TestFullEvaluation:
    """Integration tests for complete evaluation flow"""

    def test_minimum_score(self):
        """All minimum values should give lowest possible score"""
        profile = CandidateProfileRequest(
            years_experience=0,
            num_projects=0,
            skill_match=SkillMatchLevel.LOW,
            learning_velocity=LearningVelocity.LOW,
            role_readiness=RoleReadiness.NOT_READY
        )
        result = scoring_engine.evaluate(profile)
        
        # 0 + 0 + 5 + 5 + 0 = 10 (using new bucket values)
        assert result.total_score == 10
        assert result.fit_category == FitCategory.NOT_READY

    def test_maximum_score(self):
        """All maximum values should give 100 points"""
        profile = CandidateProfileRequest(
            years_experience=10,
            num_projects=10,
            skill_match=SkillMatchLevel.HIGH,
            learning_velocity=LearningVelocity.HIGH,
            role_readiness=RoleReadiness.READY
        )
        result = scoring_engine.evaluate(profile)
        
        # 25 + 25 + 20 + 15 + 15 = 100
        assert result.total_score == 100
        assert result.fit_category == FitCategory.STRONG_FIT

    def test_mixed_profile_strong_fit(self):
        """Test profile with 2 years exp, 3 projects = Strong Fit"""
        profile = CandidateProfileRequest(
            years_experience=2,
            num_projects=3,
            skill_match=SkillMatchLevel.HIGH,
            learning_velocity=LearningVelocity.MEDIUM,
            role_readiness=RoleReadiness.PARTIALLY_READY
        )
        result = scoring_engine.evaluate(profile)
        
        # 18 + 25 + 20 + 10 + 8 = 81
        assert result.total_score == 81
        assert result.fit_category == FitCategory.STRONG_FIT

    def test_conflicting_indicators(self):
        """High skill but Not Ready should still calculate correctly"""
        profile = CandidateProfileRequest(
            years_experience=0,
            num_projects=0,
            skill_match=SkillMatchLevel.HIGH,
            learning_velocity=LearningVelocity.HIGH,
            role_readiness=RoleReadiness.NOT_READY
        )
        result = scoring_engine.evaluate(profile)
        
        # 0 + 0 + 20 + 15 + 0 = 35
        assert result.total_score == 35
        assert result.fit_category == FitCategory.NOT_READY

    def test_boundary_potential_fit(self):
        """Test exact boundary for Potential Fit (40)"""
        profile = CandidateProfileRequest(
            years_experience=1,
            num_projects=1,
            skill_match=SkillMatchLevel.LOW,
            learning_velocity=LearningVelocity.HIGH,
            role_readiness=RoleReadiness.NOT_READY
        )
        result = scoring_engine.evaluate(profile)
        
        # 10 + 8 + 5 + 15 + 0 = 38 (Not Ready)
        assert result.total_score == 38
        assert result.fit_category == FitCategory.NOT_READY

    def test_explanation_generated(self):
        """Ensure explanation is generated and non-empty"""
        profile = CandidateProfileRequest(
            years_experience=1,
            num_projects=1,
            skill_match=SkillMatchLevel.MEDIUM,
            learning_velocity=LearningVelocity.MEDIUM,
            role_readiness=RoleReadiness.PARTIALLY_READY
        )
        result = scoring_engine.evaluate(profile)
        
        assert result.explanation is not None
        assert len(result.explanation) > 0
        assert "Total Score" in result.explanation


class TestDeterminism:
    """Tests to verify scoring is deterministic (same input = same output)"""

    def test_repeated_evaluation_same_result(self):
        """Same profile evaluated 100 times should give identical results"""
        profile = CandidateProfileRequest(
            years_experience=3,
            num_projects=4,
            skill_match=SkillMatchLevel.HIGH,
            learning_velocity=LearningVelocity.MEDIUM,
            role_readiness=RoleReadiness.READY
        )

        first_result = scoring_engine.evaluate(profile)
        
        for _ in range(100):
            result = scoring_engine.evaluate(profile)
            assert result.total_score == first_result.total_score
            assert result.fit_category == first_result.fit_category
