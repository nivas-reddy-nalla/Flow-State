"""
FlowState Screenshot Capture Module

High-performance screenshot capture using macOS native screencapture utility.
Provides both sync and async interfaces for integration with existing codebase.
"""

from .macos_capture import (
    MacOSCaptureEngine,
    CaptureMode,
    CaptureFormat,
    CaptureOptions,
    CaptureResult,
    PermissionError,
    quick_screenshot,
    quick_window_screenshot
)

__all__ = [
    'MacOSCaptureEngine',
    'CaptureMode', 
    'CaptureFormat',
    'CaptureOptions',
    'CaptureResult',
    'PermissionError',
    'quick_screenshot',
    'quick_window_screenshot'
]

# Version info
__version__ = '1.0.0'
