"""
Application configuration module.

Junior Dev Note:
Following the 12-Factor App methodology, we load all environment-specific
settings (like database URLs and AWS bucket names) from environment variables
rather than hardcoding them in the source code. This lets the exact same Docker
image run locally, in Jenkins CI, and on AWS ECS Fargate.
"""

import os


class Settings:
    """Simple environment variable configuration holder."""

    APP_NAME: str = os.getenv("APP_NAME", "Cloud Expense Tracker API")
    APP_ENV: str = os.getenv("APP_ENV", "development")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # Default to a local SQLite file if DATABASE_URL isn't provided yet.
    # In Docker Compose and AWS ECS, this gets overridden with Postgres.
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./expenses.db")

    # Redis URL for caching summary statistics
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # AWS configuration for future S3 export features
    AWS_REGION: str = os.getenv("AWS_REGION", "us-east-1")
    S3_BUCKET_NAME: str = os.getenv("S3_BUCKET_NAME", "expense-tracker-exports-dev")


settings = Settings()
