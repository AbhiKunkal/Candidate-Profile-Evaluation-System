# API Reference

Complete API documentation for the Candidate Profile Evaluation System.

## Base URL

```
http://localhost:8000
```

## Endpoints

### Health Check

```
GET /
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Candidate Profile Evaluation System",
  "version": "1.0.0"
}
```

---

### Submit Candidate Profile for Evaluation

```
POST /evaluate
```

**Request Body:**

| Field | Type | Required | Description | Valid Values |
|-------|------|----------|-------------|--------------|
| `years_experience` | integer | Yes | Years of professional/internship experience | 0 or greater |
| `num_projects` | integer | Yes | Number of relevant projects completed | 0 or greater |
| `skill_match` | string | Yes | Primary skill match level | `"Low"`, `"Medium"`, `"High"` |
| `learning_velocity` | string | Yes | Learning velocity indicator | `"Low"`, `"Medium"`, `"High"` |
| `role_readiness` | string | Yes | Role readiness level | `"Not Ready"`, `"Partially Ready"`, `"Ready"` |

**Example Request:**
```bash
curl -X POST "http://localhost:8000/evaluate" \
  -H "Content-Type: application/json" \
  -d '{
    "years_experience": 2,
    "num_projects": 3,
    "skill_match": "High",
    "learning_velocity": "Medium",
    "role_readiness": "Partially Ready"
  }'
```

**Success Response (201 Created):**
```json
{
  "evaluation_id": 1,
  "total_score": 81,
  "fit_category": "Strong Fit",
  "scoring_breakdown": {
    "experience": {"value": 2, "score": 18, "max_score": 25},
    "projects": {"value": 3, "score": 25, "max_score": 25},
    "skill_match": {"value": "High", "score": 20, "max_score": 20},
    "learning_velocity": {"value": "Medium", "score": 10, "max_score": 15},
    "role_readiness": {"value": "Partially Ready", "score": 8, "max_score": 15}
  },
  "explanation": "Experience (2 years): 18/25 points\nProjects (3 completed): 25/25 points\nSkill Match (High): 20/20 points\nLearning Velocity (Medium): 10/15 points\nRole Readiness (Partially Ready): 8/15 points\n\nTotal Score: 81/100 → Strong Fit"
}
```

**Error Response (422 Unprocessable Entity):**
```json
{
  "detail": [
    {
      "loc": ["body", "skill_match"],
      "msg": "Input should be 'Low', 'Medium' or 'High'",
      "type": "enum"
    }
  ]
}
```

---

### Fetch Evaluation Result

```
GET /evaluations/{evaluation_id}
```

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `evaluation_id` | integer | ID of the evaluation to retrieve |

**Example Request:**
```bash
curl -X GET "http://localhost:8000/evaluations/1"
```

**Success Response (200 OK):**
```json
{
  "evaluation_id": 1,
  "inputs": {
    "years_experience": 2,
    "num_projects": 3,
    "skill_match": "High",
    "learning_velocity": "Medium",
    "role_readiness": "Partially Ready"
  },
  "total_score": 81,
  "fit_category": "Strong Fit",
  "scoring_breakdown": {
    "experience": {"value": 2, "score": 18, "max_score": 25},
    "projects": {"value": 3, "score": 25, "max_score": 25},
    "skill_match": {"value": "High", "score": 20, "max_score": 20},
    "learning_velocity": {"value": "Medium", "score": 10, "max_score": 15},
    "role_readiness": {"value": "Partially Ready", "score": 8, "max_score": 15}
  },
  "explanation": "...",
  "created_at": "2026-02-05T16:30:00.000000"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Evaluation with ID 999 not found"
}
```

---

## Scoring Rules Reference

| Input | Max Points | Rule (Explicit Buckets) |
|-------|------------|-------------------------|
| Experience | 25 | 0→0, 1→10, 2→18, 3+→25 |
| Projects | 25 | 0→0, 1→8, 2→15, 3+→25 |
| Skill Match | 20 | Low→5, Medium→12, High→20 |
| Learning Velocity | 15 | Low→5, Medium→10, High→15 |
| Role Readiness | 15 | Not Ready→0, Partially Ready→8, Ready→15 |

## Fit Categories

| Category | Score Range |
|----------|-------------|
| Not Ready | 0-39 |
| Potential Fit | 40-69 |
| Strong Fit | 70-100 |

---

## Interactive Documentation

When the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
