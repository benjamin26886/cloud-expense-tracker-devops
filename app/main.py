"""
Main entry point for the Cloud Expense Tracker FastAPI application.

Day 1 Setup:
- Basic FastAPI application instance
- Root welcome endpoint
- /health endpoint required for Docker HEALTHCHECK and AWS Application Load Balancer (ALB)
"""

from datetime import datetime, timezone
from fastapi import FastAPI
from app import __version__
from app.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    version=__version__,
    description="REST API for tracking cloud and personal expenses, deployed on AWS ECS Fargate.",
)


@app.get("/", tags=["Root"])
def read_root():
    """Root endpoint returning basic service metadata."""
    return {
        "service": settings.APP_NAME,
        "version": __version__,
        "environment": settings.APP_ENV,
        "docs_url": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    """
    Health check endpoint.

    Junior DevOps Note:
    When we deploy this container behind an AWS Application Load Balancer (ALB)
    on ECS Fargate, the ALB target group pings `/health` every 30 seconds.
    If this returns HTTP 200 OK, the task is marked healthy and receives traffic.
    Tomorrow (Day 2) we will also add database and Redis connectivity checks here.
    """
    return {
        "status": "healthy",
        "environment": settings.APP_ENV,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
