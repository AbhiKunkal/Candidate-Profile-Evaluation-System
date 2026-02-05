# Candidate Profile Evaluation System (CPES)

A deterministic, rule-based backend system for evaluating candidate profiles with explainable scoring.

## Overview

This system evaluates candidate profiles using **explicit discrete bucket rules** and produces clear, explainable evaluation results for hiring decisions.

## Quick Start

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload
```

Visit http://localhost:8000/docs for interactive API documentation.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/evaluate` | Submit candidate profile for evaluation (returns 201 Created) |
| GET | `/evaluations/{id}` | Fetch evaluation result by ID |

## Project Structure

```
├── app/
│   ├── main.py           # FastAPI application
│   ├── models.py         # Pydantic schemas
│   ├── scoring_engine.py # Deterministic scoring logic
│   ├── database.py       # Database configuration
│   └── crud.py           # Database operations
├── docs/                 # Documentation
├── sql/                  # SQL schema
├── tests/                # Unit tests
└── requirements.txt
```

## Scoring Rules (Explicit Discrete Buckets)

The scoring uses **fixed discrete buckets** — NOT linear formulas:

### Experience (max 25 points)
| Years | Score |
|-------|-------|
| 0 | 0 |
| 1 | 10 |
| 2 | 18 |
| 3+ | 25 |

### Projects (max 25 points)
| Count | Score |
|-------|-------|
| 0 | 0 |
| 1 | 8 |
| 2 | 15 |
| 3+ | 25 |

> Higher project exposure is weighted more aggressively to reward hands-on, end-to-end experience.

### Skill Match (max 20 points)
| Level | Score |
|-------|-------|
| Low | 5 |
| Medium | 12 |
| High | 20 |

### Learning Velocity (max 15 points)
| Level | Score |
|-------|-------|
| Low | 5 |
| Medium | 10 |
| High | 15 |

### Role Readiness (max 15 points)
| Level | Score |
|-------|-------|
| Not Ready | 0 |
| Partially Ready | 8 |
| Ready | 15 |

## Fit Categories

- **Not Ready**: 0-39 points
- **Potential Fit**: 40-69 points
- **Strong Fit**: 70-100 points

## Running Tests

```bash
pytest tests/ -v
```

## Documentation

- [Architecture Design](docs/ARCHITECTURE.md)
- [Edge Cases](docs/EDGE_CASES.md)
- [API Reference](docs/API.md)

## Design Decisions

- **Explicit Buckets**: No linear formulas — follows assignment requirement for "Fixed Structure" rules
- **Single Table**: Simplified schema without unnecessary candidates table
- **201 Created**: POST endpoint persists a resource, hence 201 not 200
- **NoSQL Snapshot (Conceptual)**: A denormalized JSON document is provided to represent an immutable evaluation snapshot for explainability; this is illustrative and not required to run the system

## License

MIT
