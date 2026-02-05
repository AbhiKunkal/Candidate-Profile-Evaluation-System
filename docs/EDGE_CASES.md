# Edge Case Handling

This document describes the critical edge cases considered in the CPES evaluation system and how they are handled.

## Summary Table

| # | Edge Case | Risk Level | Handling Strategy |
|---|-----------|------------|-------------------|
| 1 | Invalid or missing inputs | High | Pydantic validation + 422 response |
| 2 | Boundary values (0, max) | Medium | Explicit scoring rules with caps |
| 3 | Conflicting indicators | Low | Independent scoring per field |
| 4 | Re-submission / duplicates | Medium | Each submission creates new record |
| 5 | Negative integer values | High | Validation rejects with error |
| 6 | Case sensitivity in enums | Medium | Strict enum matching |

---

## Edge Case 1: Invalid or Missing Inputs

### Scenario
Client submits a request with missing required fields or invalid data types.

**Examples:**
```json
// Missing field
{"years_experience": 2, "num_projects": 3}

// Wrong type
{"years_experience": "two", ...}

// Invalid enum value
{"skill_match": "SuperHigh", ...}
```

### Handling
- **Pydantic validation** automatically catches these errors
- Returns **422 Unprocessable Entity** with detailed error message
- Error response includes:
  - Which field failed
  - What was wrong
  - What was expected

### Code Location
`app/models.py` - `CandidateProfileRequest` schema with Field validators

---

## Edge Case 2: Boundary Values

### Scenario
Inputs at extreme values (zero, very high numbers).

**Examples:**
- `years_experience = 0` (no experience)
- `years_experience = 50` (exceeds cap)
- `num_projects = 0` (no projects)
- `num_projects = 100` (exceeds cap)

### Handling
| Input | Value | Score | Reasoning |
|-------|-------|-------|-----------|
| Experience | 0 years | 0 points | Explicit bucket: 0 → 0 |
| Experience | 50 years | 25 points | Explicit bucket: 3+ → 25 |
| Projects | 0 | 0 points | Explicit bucket: 0 → 0 |
| Projects | 100 | 25 points | Explicit bucket: 3+ → 25 |

### Design Decision
The scoring rules use **explicit discrete buckets**. Any value exceeding the highest defined bucket is mapped to the maximum bucket score.

**Bucket Definitions:**
- Experience: 0→0, 1→10, 2→18, 3+→25
- Projects: 0→0, 1→8, 2→15, 3+→25

### Code Location
`app/scoring_engine.py` - `calculate_experience_score()`, `calculate_projects_score()`

---

## Edge Case 3: Conflicting Indicators

### Scenario
Candidate has contradictory input combinations.

**Examples:**
- High skill match but "Not Ready" role readiness
- Zero experience but "Ready" role readiness
- High learning velocity but Low skill match

### Handling
**Each field is scored independently.** The system does not:
- Flag contradictions as errors
- Adjust scores based on other fields
- Apply logic to "correct" inconsistencies

**Rationale:**
1. **Deterministic scoring**: Same input always produces same output
2. **No subjective interpretation**: Rules are mechanical, not judgmental
3. **Transparency**: User knows exactly how each field contributes
4. **Real-world validity**: These combinations can legitimately exist

**Example Calculation:**
```
Input:
  skill_match = "High"      → 20 points
  role_readiness = "Not Ready"  → 0 points

This is valid. A candidate might have strong technical skills
but lack domain knowledge or soft skills for immediate role fit.
```

### Code Location
`app/scoring_engine.py` - Each `calculate_*_score()` function is independent

---

## Edge Case 4: Re-submission / Duplicate Evaluations

### Scenario
Same candidate profile is submitted multiple times.

### Handling
- **Each submission creates a new evaluation record**
- No deduplication or update logic
- Each record has a unique `evaluation_id` and `created_at` timestamp

**Rationale:**
1. **Audit trail**: Track all submissions over time
2. **No side effects**: POST is not idempotent by design here
3. **Simplicity**: Avoids complex deduplication logic
4. **Use case**: Evaluator might want to record multiple assessments

**Database Behavior:**
```sql
-- First submission
INSERT INTO evaluations (...) VALUES (...);  -- id = 1

-- Same profile submitted again
INSERT INTO evaluations (...) VALUES (...);  -- id = 2 (new record)
```

### Code Location
`app/crud.py` - `create_evaluation()` always creates new record

---

## Edge Case 5: Negative Integer Values

### Scenario
Client submits negative values for experience or projects.

**Example:**
```json
{"years_experience": -1, "num_projects": -5, ...}
```

### Handling
- **Pydantic validation** rejects with `ge=0` constraint
- Returns **422 Unprocessable Entity**
- **Database CHECK constraint** as secondary protection

### Validation Layers
1. **API Layer**: Pydantic `Field(..., ge=0)`
2. **Database Layer**: `CHECK(years_experience >= 0)`

### Code Location
- `app/models.py` - `CandidateProfileRequest` with `ge=0`
- `sql/schema.sql` - CHECK constraints

---

## Edge Case 6: Case Sensitivity in Enum Values

### Scenario
Client submits enum values with incorrect casing.

**Examples:**
```json
{"skill_match": "high", ...}     // lowercase
{"skill_match": "HIGH", ...}     // uppercase
{"role_readiness": "not ready"}  // wrong casing
```

### Handling
- **Strict enum matching** is enforced
- Only exact values are accepted: `"Low"`, `"Medium"`, `"High"`, `"Not Ready"`, `"Partially Ready"`, `"Ready"`
- Invalid casing returns **422 Unprocessable Entity**

**Rationale:**
1. **Explicit input**: Forces clients to use documented values
2. **No ambiguity**: "HIGH" vs "High" are treated differently
3. **API clarity**: Documented enum values are exact contracts

**Alternative Considered:**
Could normalize input (e.g., `.title()`) but rejected because:
- Adds complexity
- Masks client errors
- Assignment requires simple, deterministic rules

### Code Location
`app/models.py` - `SkillMatchLevel`, `LearningVelocity`, `RoleReadiness` enums

---

## Testing Edge Cases

All edge cases are covered by automated tests:

| Test File | Coverage |
|-----------|----------|
| `tests/test_scoring.py` | Boundary values, determinism |
| `tests/test_api.py` | Invalid inputs, missing fields, 404s |

Run tests:
```bash
pytest tests/ -v
```
