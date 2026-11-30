# Cloud Expense Tracker — DevOps Portfolio Project (WIP)

A multi-tier **Expense Tracker REST API** built with **Python (FastAPI)**, **PostgreSQL**, and **Redis**, designed as a hands-on Cloud & DevOps engineering project targeting **AWS**.

> **Status:** 🚧 *Work in Progress — Day 1: Project skeleton and initial FastAPI health service.*

## Project Goals

The goal of this repository is to build and document an end-to-end cloud deployment pipeline from scratch using standard DevOps practices:

- [x] Initialize Git repository, `.gitignore`, and environment config template
- [ ] Build FastAPI REST API with PostgreSQL persistence & Redis caching
- [ ] Containerize the service with a multi-stage `Dockerfile` and `docker-compose.yml`
- [ ] Provision AWS infrastructure (VPC, ECS Fargate, RDS, ECR, S3, ALB, CloudWatch) with **Terraform**
- [ ] Automate Jenkins CI server provisioning and hardening using **Ansible**
- [ ] Implement CI/CD pipelines with **GitHub Actions** (lint/test/validate) and **Jenkins** (build/scan/deploy)

## Planned Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Application** | Python 3.11 / FastAPI | REST API with automatic OpenAPI docs and `/health` check |
| **Database & Cache** | PostgreSQL 15 & Redis 7 | Relational storage on AWS RDS + caching for summary queries |
| **Containers** | Docker & Docker Compose | Multi-stage builds, non-root runtime user, local multi-service dev |
| **Infrastructure as Code** | Terraform | Modular AWS VPC, ECS Fargate, RDS, ECR, S3, IAM, CloudWatch |
| **Configuration Management** | Ansible | Automated setup of Ubuntu CI server (Docker, Jenkins, UFW, Trivy) |
| **CI/CD** | GitHub Actions & Jenkins | Automated testing, container vulnerability scanning, and ECR/ECS deployment |
