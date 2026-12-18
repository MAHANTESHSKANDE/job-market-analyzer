# AI-Powered Job Market Analyzer

An AI-powered career intelligence platform designed to help
job seekers discover relevant job opportunities, understand
market demand, analyze resumes, identify skill gaps, and
prepare for their careers.

## Features

- Job market analytics dashboard
- Live job listings from supported providers
- Indian and international job discovery
- Smart job title and company autocomplete
- AI-powered resume analysis
- Resume-to-job matching
- Semantic similarity using sentence embeddings
- Skill gap identification
- Personalized career roadmaps
- Salary intelligence
- Current skill demand analytics
- Interview preparation
- Job safety checker
- Job application tracking
- User authentication
- Real-time updates using WebSockets
- Scheduled background job collection

## Technology Stack

### Frontend

- React
- TypeScript
- Vite
- Recharts
- Lucide React
- Axios

### Backend

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Redis
- Celery
- WebSockets

### Artificial Intelligence

- Sentence Transformers
- Natural Language Processing
- Semantic similarity
- TF-IDF-based matching

### DevOps

- Docker
- Docker Compose
- GitHub
- Automated testing with Pytest

## Architecture

```text
React Frontend
      |
      v
FastAPI Backend
      |
      +-- PostgreSQL
      +-- Redis
      +-- Machine Learning Models
      +-- Celery Background Tasks
```

## Local Development

Clone the repository:

```bash
git clone https://github.com/MAHANTESHSKANDE/job-market-analyzer.git
cd job-market-analyzer
```

Configure the required environment variables locally.
Do not commit passwords or API keys.

Build and start the containers:

```bash
docker compose up --build -d
```

Frontend:

http://localhost:3000

Backend API:

http://localhost:8000

API Documentation:

http://localhost:8000/docs

## Data and AI Limitations

Job availability depends on the connected data providers.

Salary estimates are generated only when sufficient
comparable salary information is available.

Resume matching and job safety assessments are advisory
and do not guarantee employment or listing authenticity.

## Future Improvements

- Additional authorized Indian job data providers
- Personalized job alerts
- Improved salary coverage
- Advanced career recommendations

## Author

Mahantesh Skande

GitHub:
https://github.com/MAHANTESHSKANDE

## Project Purpose

Built as a full-stack AI and machine learning project
to address modern job search and career planning challenges.