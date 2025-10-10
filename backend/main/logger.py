"""Logging configuration for FlowState application."""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional
import colorlog
from pythonjsonlogger import jsonlogger

from main.config_loader import get_config


class LoggerSetup:
    """Configure application logging."""
    
    def __init__(self):
        self.config = get_config()
        self._configure_root_logger()
        
    def _configure_root_logger(self):
        """Configure the root logger with handlers and formatters."""
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, self.config.log_level))
        
        # Remove existing handlers
        root_logger.handlers = []
        
        # Add console handler if enabled
        if self.config.get('logging.console_output', True):
            console_handler = self._create_console_handler()
            root_logger.addHandler(console_handler)
        
        # Add file handler
        file_handler = self._create_file_handler()
        root_logger.addHandler(file_handler)
        
    def _create_console_handler(self) -> logging.Handler:
        """Create console handler with colored output."""
        console_handler = logging.StreamHandler(sys.stdout)
        
        if self.config.get('logging.colored_output', True):
            # Colored formatter for console
            formatter = colorlog.ColoredFormatter(
                '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s%(reset)s',
                datefmt='%Y-%m-%d %H:%M:%S',
                log_colors={
                    'DEBUG': 'cyan',
                    'INFO': 'green',
                    'WARNING': 'yellow',
                    'ERROR': 'red',
                    'CRITICAL': 'red,bg_white',
                },
                secondary_log_colors={},
                style='%'
            )
        else:
            # Standard formatter
            formatter = logging.Formatter(
                self.config.get('logging.format', 
                              '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            )
        
        console_handler.setFormatter(formatter)
        return console_handler
    
    def _create_file_handler(self) -> logging.Handler:
        """Create rotating file handler with JSON formatting."""
        log_file = self.config.get('logging.file', 'flowstate.log')
        log_dir = Path(log_file).parent
        
        # Create log directory if it doesn't exist
        if log_dir.name and not log_dir.exists():
            log_dir.mkdir(parents=True, exist_ok=True)
        
        # Create rotating file handler
        max_bytes = self.config.get('logging.max_size_mb', 10) * 1024 * 1024
        backup_count = self.config.get('logging.backup_count', 3)
        
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count
        )
        
        # Use JSON formatter for file logs
        json_formatter = jsonlogger.JsonFormatter(
            '%(timestamp)s %(level)s %(name)s %(message)s',
            rename_fields={'timestamp': 'asctime', 'level': 'levelname'}
        )
        
        file_handler.setFormatter(json_formatter)
        return file_handler
    
    @staticmethod
    def get_logger(name: str) -> logging.Logger:
        """Get a logger instance for a specific module.
        
        Args:
            name: Logger name (usually __name__)
            
        Returns:
            Logger instance
        """
        return logging.getLogger(name)


# Initialize logging on module import
_logger_setup: Optional[LoggerSetup] = None


def setup_logging():
    """Initialize logging configuration."""
    global _logger_setup
    if _logger_setup is None:
        _logger_setup = LoggerSetup()


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance.
    
    Args:
        name: Logger name (usually __name__)
        
    Returns:
        Logger instance
    """
    # Ensure logging is set up
    setup_logging()
    return logging.getLogger(name)


# Convenience function for module-level usage
def __getattr__(name):
    """Allow module-level logging calls."""
    if name in ('debug', 'info', 'warning', 'error', 'critical'):
        logger = get_logger('flowstate')
        return getattr(logger, name)
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'") 