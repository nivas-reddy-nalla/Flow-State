"""FlowState - Desktop Journal Bot

A desktop application for Mac that tracks and analyzes user activities.
"""

__version__ = "0.1.0"
__author__ = "FlowState Team"
__email__ = "team@flowstate.app"

# Import commonly used components
from main.config_loader import get_config
from main.logger import get_logger, setup_logging

# Initialize logging on import
setup_logging()

__all__ = [
    "__version__",
    "__author__",
    "__email__",
    "get_config", 
    "get_logger",
    "setup_logging",
]
