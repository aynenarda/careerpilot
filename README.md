# CareerPilot

AI-assisted career guidance with a dynamic mock interview and explainable multimodal assessment.

Graduation project (CMPE 491), Istanbul Bilgi University.

## Status

We are rebuilding the frontend from scratch based on the system design in our TÜBİTAK 2209-A proposal. The backend will be connected later.

## Planned structure

| Folder | Content |
|--------|---------|
| `frontend/` | Web app (React + Vite) |
| `backend/` | API server (not started yet) |
| `experiments/` | Research experiments from the proposal; each folder has its own README with method and results |

## Principles

- No API keys or passwords in the repo. They live in `.env`, which is ignored by git.
- The system does not infer emotion, stress or personality. It only reports observable presentation indicators.
- English level is shown as a CEFR-aligned estimate, not an official certificate.
