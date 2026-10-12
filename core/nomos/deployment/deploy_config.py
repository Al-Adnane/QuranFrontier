"""
Task 30 - Deployment Configuration
Manages deployment configuration for development, staging, and production
environments and generates docker-compose.yml content.
"""

import json
import os
from datetime import datetime, timezone
from typing import Any, Optional


class DeploymentConfig:
    """Manages deployment configuration."""

    ENVIRONMENTS = ["development", "staging", "production"]

    # Default port map
    _PORTS = {
        "api": 8000,
        "frontend": 3000,
        "postgres": 5432,
        "redis": 6379,
        "neo4j_bolt": 7687,
        "neo4j_http": 7474,
        "milvus": 19530,
        "prometheus": 9090,
    }

    _BASE_CONFIG: dict[str, Any] = {
        "app_name": "quranfrontier",
        "version": "1.0.0",
        "api_prefix": "/api/v1",
        "cors_origins": ["*"],
        "log_level": "INFO",
        "workers": 1,
        "timeout": 30,
        "database": {
            "host": "localhost",
            "port": 5432,
            "name": "quranfrontier",
            "user": "quranfrontier",
            "password": "changeme",
            "pool_size": 5,
        },
        "redis": {
            "host": "localhost",
            "port": 6379,
            "db": 0,
            "ttl": 3600,
        },
        "neo4j": {
            "host": "localhost",
            "port": 7687,
            "user": "neo4j",
            "password": "changeme",
        },
        "features": {
            "graphql": True,
            "knowledge_graph": True,
            "uncertainty_quantification": True,
        },
    }

    _ENV_OVERRIDES: dict[str, dict] = {
        "development": {
            "debug": True,
            "log_level": "DEBUG",
            "workers": 1,
            "reload": True,
            "cors_origins": ["*"],
            "database": {"pool_size": 2},
        },
        "staging": {
            "debug": False,
            "log_level": "INFO",
            "workers": 2,
            "reload": False,
            "cors_origins": ["https://staging.quranfrontier.org"],
            "database": {"pool_size": 5},
        },
        "production": {
            "debug": False,
            "log_level": "WARNING",
            "workers": 4,
            "reload": False,
            "cors_origins": ["https://quranfrontier.org", "https://www.quranfrontier.org"],
            "database": {"pool_size": 20},
            "timeout": 60,
        },
    }

    # ---------------------------------------------------------------------------
    # Public API
    # ---------------------------------------------------------------------------

    def get_config(self, env: str) -> dict:
        """Get configuration for the given environment."""
        if env not in self.ENVIRONMENTS:
            raise ValueError(
                f"Unknown environment '{env}'. Valid: {self.ENVIRONMENTS}"
            )
        config = self._deep_merge(dict(self._BASE_CONFIG), self._ENV_OVERRIDES[env])
        config["environment"] = env
        config["generated_at"] = datetime.now(timezone.utc).isoformat() + "Z"
        # Inject port map
        config["ports"] = dict(self._PORTS)
        return config

    def validate_config(self, config: dict) -> bool:
        """Validate deployment configuration."""
        required_top = ["app_name", "version", "api_prefix", "database", "redis"]
        for key in required_top:
            if key not in config:
                return False

        db = config.get("database", {})
        for db_key in ("host", "port", "name", "user"):
            if not db.get(db_key):
                return False

        redis = config.get("redis", {})
        for r_key in ("host", "port"):
            if r_key not in redis:
                return False

        workers = config.get("workers", 0)
        if not isinstance(workers, int) or workers < 1:
            return False

        return True

    def generate_docker_compose(self) -> str:
        """Generate docker-compose.yml content."""
        compose = {
            "version": "3.9",
            "services": {
                "api": {
                    "build": {"context": ".", "dockerfile": "Dockerfile"},
                    "image": "quranfrontier-api:latest",
                    "container_name": "qf-api",
                    "ports": [f"{self._PORTS['api']}:{self._PORTS['api']}"],
                    "environment": [
                        "DATABASE_URL=postgresql://quranfrontier:changeme@postgres:5432/quranfrontier",
                        "REDIS_URL=redis://redis:6379/0",
                        f"NEO4J_BOLT_URI=bolt://neo4j:{self._PORTS['neo4j_bolt']}",
                        "LOG_LEVEL=INFO",
                        f"WORKERS=2",
                    ],
                    "depends_on": ["postgres", "redis", "neo4j"],
                    "restart": "unless-stopped",
                    "networks": ["qf-network"],
                    "healthcheck": {
                        "test": [
                            "CMD",
                            "curl",
                            "-f",
                            f"http://localhost:{self._PORTS['api']}/health",
                        ],
                        "interval": "30s",
                        "timeout": "10s",
                        "retries": 3,
                    },
                },
                "postgres": {
                    "image": "postgres:15-alpine",
                    "container_name": "qf-postgres",
                    "environment": {
                        "POSTGRES_DB": "quranfrontier",
                        "POSTGRES_USER": "quranfrontier",
                        "POSTGRES_PASSWORD": "changeme",
                    },
                    "ports": [f"{self._PORTS['postgres']}:{self._PORTS['postgres']}"],
                    "volumes": ["postgres_data:/var/lib/postgresql/data"],
                    "restart": "unless-stopped",
                    "networks": ["qf-network"],
                },
                "redis": {
                    "image": "redis:7-alpine",
                    "container_name": "qf-redis",
                    "ports": [f"{self._PORTS['redis']}:{self._PORTS['redis']}"],
                    "volumes": ["redis_data:/data"],
                    "restart": "unless-stopped",
                    "networks": ["qf-network"],
                },
                "neo4j": {
                    "image": "neo4j:5-community",
                    "container_name": "qf-neo4j",
                    "environment": {
                        "NEO4J_AUTH": "neo4j/changeme",
                        "NEO4J_PLUGINS": '["apoc", "graph-data-science"]',
                    },
                    "ports": [
                        f"{self._PORTS['neo4j_bolt']}:{self._PORTS['neo4j_bolt']}",
                        f"{self._PORTS['neo4j_http']}:{self._PORTS['neo4j_http']}",
                    ],
                    "volumes": [
                        "neo4j_data:/data",
                        "neo4j_logs:/logs",
                    ],
                    "restart": "unless-stopped",
                    "networks": ["qf-network"],
                },
                "frontend": {
                    "image": "quranfrontier-frontend:latest",
                    "container_name": "qf-frontend",
                    "ports": [f"{self._PORTS['frontend']}:{self._PORTS['frontend']}"],
                    "environment": [
                        f"API_BASE_URL=http://api:{self._PORTS['api']}",
                    ],
                    "depends_on": ["api"],
                    "restart": "unless-stopped",
                    "networks": ["qf-network"],
                },
            },
            "volumes": {
                "postgres_data": None,
                "redis_data": None,
                "neo4j_data": None,
                "neo4j_logs": None,
            },
            "networks": {
                "qf-network": {"driver": "bridge"}
            },
        }

        # Render as YAML manually (avoid yaml dependency)
        return _dict_to_yaml(compose)

    # ---------------------------------------------------------------------------
    # Private helpers
    # ---------------------------------------------------------------------------

    @staticmethod
    def _deep_merge(base: dict, override: dict) -> dict:
        """Recursively merge override into base."""
        result = dict(base)
        for k, v in override.items():
            if isinstance(v, dict) and isinstance(result.get(k), dict):
                result[k] = DeploymentConfig._deep_merge(result[k], v)
            else:
                result[k] = v
        return result


# ---------------------------------------------------------------------------
# Minimal YAML renderer (standard-library only)
# ---------------------------------------------------------------------------

def _dict_to_yaml(obj: Any, indent: int = 0) -> str:
    """Convert a nested dict/list structure to YAML string."""
    pad = "  " * indent
    lines = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if v is None:
                lines.append(f"{pad}{k}: {{}}")
            elif isinstance(v, (dict, list)):
                lines.append(f"{pad}{k}:")
                lines.append(_dict_to_yaml(v, indent + 1))
            elif isinstance(v, bool):
                lines.append(f"{pad}{k}: {str(v).lower()}")
            elif isinstance(v, (int, float)):
                lines.append(f"{pad}{k}: {v}")
            else:
                # Quote strings that need it
                sv = str(v)
                if any(c in sv for c in (':', '#', '[', ']', '{', '}', ',', '&', '*', '?', '|', '>', '!', '%', '@', '`')):
                    sv = f'"{sv}"'
                lines.append(f"{pad}{k}: {sv}")
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, (dict, list)):
                sub = _dict_to_yaml(item, indent + 1)
                # Prefix first line with "- "
                first, *rest = sub.split("\n")
                lines.append(f"{pad}- {first.lstrip()}")
                lines.extend(rest)
            else:
                sv = str(item)
                if any(c in sv for c in (':', '#', '[', ']')):
                    sv = f'"{sv}"'
                lines.append(f"{pad}- {sv}")
    return "\n".join(lines)
