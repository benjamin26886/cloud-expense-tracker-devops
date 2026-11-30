# Initial Architecture & Design Notes (Day 1)

*Author: Nicholas (Junior Cloud/DevOps Project Notes)*

## Why I Chose This Architecture

When planning this portfolio project, I wanted to avoid a "toy" single-container app and instead design a realistic multi-tier architecture that mirrors what companies actually run on **AWS**:

1. **Stateless API Tier (FastAPI on AWS ECS Fargate):**
   - Keeping the Python API stateless means we can scale from 1 to N containers behind an **Application Load Balancer (ALB)** without losing user data.
   - Using **ECS Fargate** instead of raw EC2 instances for the app tier means we don't have to patch OS kernels for the application nodes, while we *do* use EC2 + **Ansible** for our dedicated **Jenkins CI server** to demonstrate Linux configuration management skills.

2. **Database Tier (PostgreSQL on Amazon RDS):**
   - Placed in **private subnets** with no public IP address.
   - Only the ECS Tasks Security Group is allowed to connect on port `5432`.

3. **Caching Layer (Redis):**
   - Dashboard and summary calls (`GET /api/v1/expenses/summary/stats`) run `SUM` and `GROUP BY` queries. Caching the result in Redis with a 60-second TTL reduces load on PostgreSQL.
   - **Important resilience pattern:** If Redis goes down, the API shouldn't crash—it should log a warning and fall back to querying PostgreSQL directly.

4. **CI/CD Split (GitHub Actions + Jenkins):**
   - **GitHub Actions** runs fast pre-merge checks on every push/PR (`flake8` linting, `pytest` unit tests, and `terraform fmt/validate`).
   - **Jenkins** (provisioned via **Ansible**) handles the heavy deployment pipeline: building the Docker image, scanning it for CVEs with **Trivy**, pushing to **Amazon ECR**, and triggering a rolling update on **ECS Fargate**.

## Next Steps for Tomorrow (Day 2)
- Set up SQLAlchemy models (`app/database.py`, `app/models.py`) and Pydantic schemas (`app/schemas.py`).
- Implement full CRUD endpoints for expenses.
- Add Redis cache wrapper and unit test coverage with `pytest`.
