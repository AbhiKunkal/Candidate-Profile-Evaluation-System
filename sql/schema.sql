-- ============================================
-- CPES Database Schema
-- Candidate Profile Evaluation System
-- ============================================

-- Design Decision: Single evaluations table (no separate candidates table)
-- Rationale: Assignment does not require candidate identity management,
-- cross-evaluation aggregation, or historical tracking per candidate.
-- This is the simplest design that meets requirements.

-- Evaluations table: Stores each evaluation with complete scoring breakdown
CREATE TABLE evaluations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    
    -- Input fields (mandatory per assignment)
    years_experience INTEGER NOT NULL CHECK(years_experience >= 0),
    num_projects INTEGER NOT NULL CHECK(num_projects >= 0),
    skill_match TEXT NOT NULL CHECK(skill_match IN ('Low', 'Medium', 'High')),
    learning_velocity TEXT NOT NULL CHECK(learning_velocity IN ('Low', 'Medium', 'High')),
    role_readiness TEXT NOT NULL CHECK(role_readiness IN ('Not Ready', 'Partially Ready', 'Ready')),
    
    -- Scoring breakdown (stored for audit trail)
    experience_score INTEGER NOT NULL CHECK(experience_score >= 0 AND experience_score <= 25),
    projects_score INTEGER NOT NULL CHECK(projects_score >= 0 AND projects_score <= 25),
    skill_score INTEGER NOT NULL CHECK(skill_score >= 0 AND skill_score <= 20),
    velocity_score INTEGER NOT NULL CHECK(velocity_score >= 0 AND velocity_score <= 15),
    readiness_score INTEGER NOT NULL CHECK(readiness_score >= 0 AND readiness_score <= 15),
    total_score INTEGER NOT NULL CHECK(total_score >= 0 AND total_score <= 100),
    
    -- Result
    fit_category TEXT NOT NULL CHECK(fit_category IN ('Not Ready', 'Potential Fit', 'Strong Fit')),
    explanation TEXT NOT NULL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index for filtering by fit category
CREATE INDEX idx_evaluations_fit_category ON evaluations(fit_category);


-- ============================================
-- SCORING RULES REFERENCE (Explicit Buckets)
-- ============================================
-- Experience:
--   0 years → 0 points
--   1 year → 10 points
--   2 years → 18 points
--   3+ years → 25 points (max)
--
-- Projects:
--   0 projects → 0 points
--   1 project → 8 points
--   2 projects → 15 points
--   3+ projects → 25 points (max)
--
-- Skill Match:
--   Low → 5 points
--   Medium → 12 points
--   High → 20 points (max)
--
-- Learning Velocity:
--   Low → 5 points
--   Medium → 10 points
--   High → 15 points (max)
--
-- Role Readiness:
--   Not Ready → 0 points
--   Partially Ready → 8 points
--   Ready → 15 points (max)


-- ============================================
-- SAMPLE DATA
-- ============================================

-- Sample evaluation: Strong Fit (3+ years, 3+ projects, all High/Ready)
INSERT INTO evaluations (
    years_experience, num_projects,
    skill_match, learning_velocity, role_readiness,
    experience_score, projects_score, skill_score,
    velocity_score, readiness_score, total_score,
    fit_category, explanation
) VALUES (
    4, 5,
    'High', 'High', 'Ready',
    25, 25, 20, 15, 15, 100,
    'Strong Fit',
    'Experience (4 years): 25/25 points
Projects (5 completed): 25/25 points
Skill Match (High): 20/20 points
Learning Velocity (High): 15/15 points
Role Readiness (Ready): 15/15 points

Total Score: 100/100 → Strong Fit'
);

-- Sample evaluation: Potential Fit (2 years, 2 projects, medium indicators)
INSERT INTO evaluations (
    years_experience, num_projects,
    skill_match, learning_velocity, role_readiness,
    experience_score, projects_score, skill_score,
    velocity_score, readiness_score, total_score,
    fit_category, explanation
) VALUES (
    2, 2,
    'Medium', 'Medium', 'Partially Ready',
    18, 15, 12, 10, 8, 63,
    'Potential Fit',
    'Experience (2 years): 18/25 points
Projects (2 completed): 15/25 points
Skill Match (Medium): 12/20 points
Learning Velocity (Medium): 10/15 points
Role Readiness (Partially Ready): 8/15 points

Total Score: 63/100 → Potential Fit'
);

-- Sample evaluation: Not Ready (0 years, 1 project, low indicators)
INSERT INTO evaluations (
    years_experience, num_projects,
    skill_match, learning_velocity, role_readiness,
    experience_score, projects_score, skill_score,
    velocity_score, readiness_score, total_score,
    fit_category, explanation
) VALUES (
    0, 1,
    'Low', 'Low', 'Not Ready',
    0, 8, 5, 5, 0, 18,
    'Not Ready',
    'Experience (0 years): 0/25 points
Projects (1 completed): 8/25 points
Skill Match (Low): 5/20 points
Learning Velocity (Low): 5/15 points
Role Readiness (Not Ready): 0/15 points

Total Score: 18/100 → Not Ready'
);
