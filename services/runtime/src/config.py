from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = {"env_prefix": "", "case_sensitive": False}

    # PostgreSQL
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "limes"
    postgres_user: str = "limes"
    postgres_password: str = ""

    # OPA
    opa_url: str = "http://localhost:8181"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "phi3:mini"

    # Leakguard edge session service
    leakguard_url: str = "http://localhost:8001"

    # Langfuse
    langfuse_host: str = "http://localhost:3001"
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""

    # Feature flags
    limes_env: str = "development"
    limes_log_level: str = "info"
    limes_allow_frontier: int = 0
    limes_tenant: str = "poc-helvetia"

    # Runtime
    runtime_host: str = "0.0.0.0"
    runtime_port: int = 8000


settings = Settings()
