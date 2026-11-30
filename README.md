# Cloud Expense Tracker — DevOps Portfolio Project (WIP)

A multi-tier **Expense Tracker REST API** built with **Python (FastAPI)**, **PostgreSQL**, and **Redis**, designed as a hands-on Cloud & DevOps engineering project targeting **AWS**.

> **Status:** 🚧 *Work in Progress — Day 1 complete: Project skeleton, FastAPI `/health` endpoint, and architecture design notes.*

## Project Roadmap

- [x] **Day 1:** Initialize Git repository, `.gitignore`, initial FastAPI `/health` service, and architecture design notes
- [ ] **Day 2:** Build FastAPI CRUD endpoints with SQLAlchemy (PostgreSQL/SQLite) & Redis summary caching + `pytest` tests
- [ ] **Day 3:** Containerize the service with a multi-stage `Dockerfile` (non-root user) and `docker-compose.yml`
- [ ] **Day 4:** Provision core AWS networking & data layer (VPC, Subnets, Security Groups, RDS, ECR, S3) with **Terraform**
- [ ] **Day 5:** Provision AWS compute & observability (IAM least-privilege roles, ECS Fargate, ALB, CloudWatch) with **Terraform**
- [ ] **Day 6:** Automate Jenkins CI server provisioning and Linux hardening using **Ansible** roles
- [ ] **Day 7:** Implement CI/CD pipelines with **GitHub Actions** and **Jenkins** (`Jenkinsfile` + Trivy scan + ECS deploy)

## Planned Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Application** | Python 3.11 / FastAPI | REST API with automatic OpenAPI docs and `/health` check |
| **Database & Cache** | PostgreSQL 15 & Redis 7 | Relational storage on AWS RDS + caching for summary queries |
| **Containers** | Docker & Docker Compose | Multi-stage builds, non-root runtime user, local multi-service dev |
| **Infrastructure as Code** | Terraform | Modular AWS VPC, ECS Fargate, RDS, ECR, S3, IAM, CloudWatch |
| **Configuration Management** | Ansible | Automated setup of Ubuntu CI server (Docker, Jenkins, UFW, Trivy) |
| **CI/CD** | GitHub Actions & Jenkins | Automated testing, container vulnerability scanning, and ECR/ECS deployment |

## Running Locally (Day 1 Quickstart)

```bash
# 1. Create and activate a Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy sample environment variables
cp .env.example .env

# 4. Start the FastAPI development server
uvicorn app.main:app --reload --port 8000
```

Once running, check:
- Health endpoint: `http://localhost:8000/health`
- Interactive Swagger UI: `http://localhost:8000/docs`
- Design notes: [`docs/architecture-notes.md`](docs/architecture-notes.md)
