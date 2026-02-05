# System Architecture

This document explains the architecture of the Candidate Profile Evaluation System (CPES).

## Overview

The system follows a classic **3-layer architecture** pattern, separating concerns between API handling, business logic, and data persistence.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CLIENT (API Consumer)                              │
│                    (Postman, Frontend App, curl, etc.)                       │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │ HTTP Request
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API LAYER                                       │
│                            (FastAPI Router)                                  │
│ ┌─────────────────────────────────┬─────────────────────────────────────┐   │
│ │    POST /evaluate               │     GET /evaluations/{id}           │   │
│ │    Submit candidate profile     │     Fetch stored evaluation         │   │
│ │    Returns: 201 + result        │     Returns: 200 + details          │   │
│ └─────────────────────────────────┴─────────────────────────────────────┘   │
│                                                                              │
│  Responsibilities:                                                           │
│  • Request validation (Pydantic schemas)                                     │
│  • HTTP status code handling                                                 │
│  • Error response formatting                                                 │
│  • OpenAPI documentation (201 = resource persisted)                          │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │ Validated Input
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            LOGIC LAYER                                       │
│                          (Scoring Engine)                                    │
│                                                                              │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │              ScoringEngine (Explicit Discrete Buckets)                 │  │
│  │                                                                        │  │
│  │  calculate_experience_score(years):                                    │  │
│  │      0 yrs → 0 | 1 yr → 10 | 2 yrs → 18 | 3+ yrs → 25                 │  │
│  │                                                                        │  │
│  │  calculate_projects_score(count):                                      │  │
│  │      0 → 0 | 1 → 8 | 2 → 15 | 3+ → 25                                 │  │
│  │                                                                        │  │
│  │  calculate_skill_score(level):                                         │  │
│  │      Low → 5 | Medium → 12 | High → 20                                │  │
│  │                                                                        │  │
│  │  calculate_velocity_score(level):                                      │  │
│  │      Low → 5 | Medium → 10 | High → 15                                │  │
│  │                                                                        │  │
│  │  calculate_readiness_score(level):                                     │  │
│  │      Not Ready → 0 | Partially Ready → 8 | Ready → 15                 │  │
│  │                                                                        │  │
│  │  determine_fit_category(score):                                        │  │
│  │      0-39: Not Ready | 40-69: Potential Fit | 70-100: Strong Fit      │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│  Responsibilities:                                                           │
│  • Apply deterministic scoring using EXPLICIT BUCKETS (no formulas)          │
│  • Calculate total score                                                     │
│  • Determine fit category                                                    │
│  • Generate human-readable explanation                                       │
│  • NO external dependencies or randomness                                    │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │ Evaluation Result
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           STORAGE LAYER                                      │
│                     (SQLAlchemy + SQLite)                                    │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                     evaluations table                                 │   │
│  │                     (Single table design)                             │   │
│  │  ─────────────────────────────────────────────────────────────────── │   │
│  │  id (PK)                                                              │   │
│  │  years_experience, num_projects                                       │   │
│  │  skill_match, learning_velocity, role_readiness                       │   │
│  │  experience_score, projects_score, skill_score                        │   │
│  │  velocity_score, readiness_score, total_score                         │   │
│  │  fit_category, explanation                                            │   │
│  │  created_at                                                           │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  Design Decision: Single table (no separate candidates table)                │
│  Rationale: Assignment does not require candidate identity management,       │
│  cross-evaluation aggregation, or historical tracking per candidate.         │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Data Flow

### Submit Evaluation (POST /evaluate)

```
1. Client sends POST request with candidate profile JSON
2. API Layer validates input using Pydantic schema
   ├── Invalid input → Return 422 Unprocessable Entity
   └── Valid input → Continue
3. Logic Layer (ScoringEngine) processes using EXPLICIT BUCKETS:
   a. Experience: 0→0, 1→10, 2→18, 3+→25
   b. Projects: 0→0, 1→8, 2→15, 3+→25
   c. Skill Match: Low→5, Medium→12, High→20
   d. Velocity: Low→5, Medium→10, High→15
   e. Readiness: NotReady→0, Partial→8, Ready→15
   f. Sum all scores → total_score
   g. Determine fit_category from total_score
   h. Generate human-readable explanation
4. Storage Layer persists the evaluation (resource created)
5. API Layer returns 201 Created with evaluation result
```

### Fetch Evaluation (GET /evaluations/{id})

```
1. Client sends GET request with evaluation ID
2. Storage Layer queries for evaluation
   ├── Not found → Return 404 Not Found
   └── Found → Continue
3. API Layer formats response with:
   - Original inputs
   - Scoring breakdown
   - Total score
   - Fit category
   - Explanation
4. Return 200 with complete evaluation details
```

## Design Decisions

### Why Explicit Discrete Buckets (NOT Formulas)?

The assignment specifies **"Scoring Rules (Fixed Structure)"**. This means:
1. Rules must be explicit and deterministic
2. Linear formulas like `years * 5` are **invented logic**, not fixed rules
3. Discrete buckets (0→0, 1→10, 2→18, 3+→25) are explicit and auditable
4. Same input always produces same output (no interpretation needed)

### Why Single Table (No Candidates Table)?

1. **Requirement-driven**: Assignment does NOT require candidate identity tracking
2. **Simplicity**: Minimal schema that fulfills requirements
3. **No over-engineering**: Avoids "resume-driven architecture"
4. **Easy to extend**: Can add candidates table later if needed

### Why 3-Layer Architecture?

1. **Separation of Concerns**: Each layer has a single responsibility
2. **Testability**: Scoring engine can be tested independently of HTTP/database
3. **Maintainability**: Changes to one layer don't affect others
4. **Simplicity**: Clear, straightforward design suitable for the assignment scope

### Why SQLite?

1. **Zero Configuration**: No separate database server needed
2. **Single File**: Easy to inspect, backup, and share
3. **Sufficient for Demo**: Handles the evaluation use case well
4. **Production-Upgradeable**: Same SQLAlchemy code works with PostgreSQL

### Why Store Scoring Breakdown?

1. **Audit Trail**: Can verify how each score was calculated
2. **No Recalculation**: Fetch endpoint doesn't need scoring engine
3. **Historical Accuracy**: If rules change, old evaluations remain valid

## File Structure Mapping

| Layer | Files |
|-------|-------|
| API | `app/main.py` |
| Logic | `app/scoring_engine.py` |
| Storage | `app/database.py`, `app/crud.py` |
| Models | `app/models.py` (shared schemas) |
