"""
Configuration Management
Week 16: Copilot settings and environment variables
"""

import os
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum


class Environment(str, Enum):
    """Deployment environment"""
    DEV = "development"
    STAGING = "staging"
    PROD = "production"


class CopilotConfig(BaseModel):
    """Main configuration for copilot"""
    
    # Environment
    env: Environment = Field(default=Environment.DEV)
    debug: bool = Field(default=False)
    
    # API Keys
    openai_api_key: str = Field(default="")
    langfuse_public_key: str = Field(default="")
    langfuse_secret_key: str = Field(default="")
    
    # Embedding Model
    embedding_model: str = Field(default="text-embedding-3-small")
    embedding_batch_size: int = Field(default=100)
    
    # LLM Configuration
    llm_model: str = Field(default="gpt-4-turbo")
    llm_temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    llm_max_tokens: int = Field(default=500, ge=100, le=2000)
    llm_timeout: int = Field(default=30)
    
    # Retrieval Configuration
    retrieval_top_k: int = Field(default=3, ge=1, le=10)
    retrieval_score_threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    use_reranking: bool = Field(default=False)
    
    # Chroma Configuration
    chroma_collection_name: str = Field(default="northwind_support")
    chroma_db_path: Optional[str] = Field(default=None)  # None = in-memory
    
    # Observability
    langfuse_enabled: bool = Field(default=True)
    enable_cost_tracking: bool = Field(default=True)
    enable_tracing: bool = Field(default=True)
    log_level: str = Field(default="INFO")
    
    # Evaluation
    eval_golden_set_path: str = Field(default="eval/golden_set.csv")
    eval_batch_size: int = Field(default=10)
    
    # Experiment
    exp_results_dir: str = Field(default="experiments/results")
    
    class Config:
        env_prefix = "COPILOT_"
        case_sensitive = False


def load_config_from_env() -> CopilotConfig:
    """Load configuration from environment variables"""
    
    return CopilotConfig(
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        langfuse_public_key=os.getenv("LANGFUSE_PUBLIC_KEY", ""),
        langfuse_secret_key=os.getenv("LANGFUSE_SECRET_KEY", ""),
        env=Environment(os.getenv("ENV", "development")),
        debug=os.getenv("DEBUG", "false").lower() == "true",
    )


def get_config() -> CopilotConfig:
    """Get global config instance"""
    return load_config_from_env()


# Default production-like config
PRODUCTION_CONFIG = CopilotConfig(
    env=Environment.PROD,
    debug=False,
    llm_temperature=0.1,  # More factual
    retrieval_score_threshold=0.75,  # Higher threshold
    langfuse_enabled=True,
    enable_cost_tracking=True,
    enable_tracing=True,
    use_reranking=True,
)

# Development config
DEV_CONFIG = CopilotConfig(
    env=Environment.DEV,
    debug=True,
    llm_temperature=0.2,
    retrieval_score_threshold=0.7,
    langfuse_enabled=True,
    enable_cost_tracking=True,
)
