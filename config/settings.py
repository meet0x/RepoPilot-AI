"""
RepoPilot AI - Configuration Settings

Manages environment variables and application configuration.
All settings are loaded from .env file or environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent

class OpenRouterConfig:
    """OpenRouter API Configuration for LLM access."""
    
    API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    BASE_URL: str = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    MODEL: str = os.getenv("LLM_MODEL", "nvidia/nemotron-3-nano-30b-a3b:free")
    
    # Model capabilities
    MAX_TOKENS: int = 4096
    REASONING_ENABLED: bool = True
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that required API configuration is present."""
        if not cls.API_KEY:
            raise ValueError("OPENROUTER_API_KEY is not set in environment variables")
        return True


class AppConfig:
    """Application-wide configuration."""
    
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Supported file extensions
    SUPPORTED_EXTENSIONS: set = {
        '.py', '.js', '.ts', '.jsx', '.tsx', '.html', '.css', '.scss',
        '.json', '.yml', '.yaml', '.md', '.txt', '.xml', '.sql',
        '.go', '.rs', '.java', '.kt', '.swift', '.cpp', '.c', '.h', '.hpp',
        '.cs', '.rb', '.php', '.sh', '.bash', '.r', '.scala', '.vue', '.svelte',
    }
    
    # Patterns to ignore when scanning repositories
    IGNORE_PATTERNS: set = {
        'node_modules', '__pycache__', '.git', '.venv', 'venv', 'env',
        'dist', 'build', '.next', '.nuxt', 'target', 'out', 'bin', 'obj',
        '.idea', '.vscode', 'coverage', '.pytest_cache', '.mypy_cache', 'vendor',
    }


class RepoConfig:
    """Repository management configuration."""
    
    # Base directory for cloned repositories
    REPOS_DIR: Path = BASE_DIR / "data" / "repos"
    
    # Base directory for index files
    INDEX_DIR: Path = BASE_DIR / "data" / "index"
    
    # Maximum repository size in MB (0 = unlimited)
    MAX_REPO_SIZE_MB: int = int(os.getenv("MAX_REPO_SIZE_MB", "500"))
    
    # Default clone depth (1 = shallow clone)
    CLONE_DEPTH: int = 1
    
    # Maximum files to index
    MAX_FILES_TO_INDEX: int = 10000
    
    # Maximum file size to index in KB
    MAX_FILE_SIZE_KB: int = 500
    
    @classmethod
    def ensure_dirs(cls):
        """Ensure repository directories exist."""
        cls.REPOS_DIR.mkdir(parents=True, exist_ok=True)
        cls.INDEX_DIR.mkdir(parents=True, exist_ok=True)


# Export configurations
__all__ = [
    "BASE_DIR",
    "OpenRouterConfig",
    "AppConfig",
    "RepoConfig",
]

