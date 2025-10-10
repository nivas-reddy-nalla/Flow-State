"""Configuration loader for FlowState application."""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path


class ConfigLoader:
    """Loads and manages application configuration."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration loader.
        
        Args:
            config_path: Path to configuration file. If None, looks for config.yaml
                        in the project root directory.
        """
        if config_path is None:
            # Find config.yaml in project root
            current_dir = Path(__file__).parent.parent
            config_path = current_dir / "config.yaml"
        
        self.config_path = Path(config_path)
        self._config = self._load_config()
        
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        with open(self.config_path, 'r') as f:
            config = yaml.safe_load(f)
            
        # Override with environment variables if present
        self._apply_env_overrides(config)
        
        return config
    
    def _apply_env_overrides(self, config: Dict[str, Any]) -> None:
        """Apply environment variable overrides to configuration."""
        # Example: FLOWSTATE_DEBUG=true overrides app.debug
        env_prefix = "FLOWSTATE_"
        
        for key, value in os.environ.items():
            if key.startswith(env_prefix):
                # Convert FLOWSTATE_APP_DEBUG to ['app', 'debug']
                config_path = key[len(env_prefix):].lower().split('_')
                self._set_nested_value(config, config_path, value)
    
    def _set_nested_value(self, config: Dict[str, Any], path: list, value: str) -> None:
        """Set a nested configuration value."""
        current = config
        for key in path[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        # Convert string values to appropriate types
        if value.lower() in ('true', 'false'):
            value = value.lower() == 'true'
        elif value.isdigit():
            value = int(value)
        else:
            try:
                value = float(value)
            except ValueError:
                pass  # Keep as string
                
        current[path[-1]] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation.
        
        Args:
            key: Configuration key in dot notation (e.g., 'app.debug')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
                
        return value
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """Get entire configuration section.
        
        Args:
            section: Section name (e.g., 'database', 'ollama')
            
        Returns:
            Configuration section as dictionary
        """
        return self._config.get(section, {})
    
    @property
    def app_name(self) -> str:
        """Get application name."""
        return self.get('app.name', 'FlowState')
    
    @property
    def app_version(self) -> str:
        """Get application version."""
        return self.get('app.version', '0.1.0')
    
    @property
    def debug_mode(self) -> bool:
        """Check if debug mode is enabled."""
        return self.get('app.debug', False)
    
    @property
    def database_path(self) -> str:
        """Get database path."""
        return self.get('database.path', 'flowstate.db')
    
    @property
    def log_level(self) -> str:
        """Get logging level."""
        return self.get('logging.level', 'INFO')
    
    def reload(self) -> None:
        """Reload configuration from file."""
        self._config = self._load_config()


# Global configuration instance
_config_instance: Optional[ConfigLoader] = None


def get_config() -> ConfigLoader:
    """Get global configuration instance."""
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader()
    return _config_instance 