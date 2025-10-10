#!/usr/bin/env python3
"""
macOS Screenshot Capture Module for FlowState

Leverages macOS native screencapture utility for high-performance, zero-dependency screenshot capture.
Supports multiple capture modes, async operation, and comprehensive error handling.
"""

import asyncio
import subprocess
import tempfile
import time
import os
import logging
from typing import Optional, Dict, Any, Tuple, List
from pathlib import Path
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class CaptureMode(Enum):
    """Screenshot capture modes supported by macOS screencapture"""
    FULL_SCREEN = "fullscreen"
    WINDOW = "window"
    SELECTION = "selection"
    DISPLAY = "display"


class CaptureFormat(Enum):
    """Supported image formats"""
    PNG = "png"
    JPG = "jpg"
    PDF = "pdf"
    TIFF = "tiff"


@dataclass
class CaptureOptions:
    """Configuration options for screenshot capture"""
    silent: bool = True  # -x flag (no sound/flash)
    no_shadow: bool = False  # -o flag
    delay: Optional[int] = None  # -T seconds
    format: CaptureFormat = CaptureFormat.PNG
    quality: Optional[float] = None  # For JPG format (0.0-1.0)
    display_id: Optional[int] = None  # For multi-display setups
    
    def to_flags(self) -> List[str]:
        """Convert options to screencapture command flags"""
        flags = []
        
        if self.silent:
            flags.append("-x")
        
        if self.no_shadow:
            flags.append("-o")
            
        if self.delay is not None:
            flags.extend(["-T", str(self.delay)])
            
        if self.display_id is not None:
            flags.extend(["-D", str(self.display_id)])
            
        return flags


@dataclass
class CaptureResult:
    """Result of a screenshot capture operation"""
    success: bool
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    capture_time_ms: Optional[float] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class PermissionError(Exception):
    """Raised when screen recording permission is not granted"""
    pass


class MacOSCaptureEngine:
    """High-performance macOS screenshot capture engine using native screencapture utility"""
    
    def __init__(self, temp_dir: Optional[str] = None):
        """
        Initialize the macOS capture engine
        
        Args:
            temp_dir: Directory for temporary files (default: system temp)
        """
        self.temp_dir = temp_dir or tempfile.gettempdir()
        self.capture_count = 0
        self.total_capture_time = 0.0
        
        # Verify macOS platform
        if os.uname().sysname != 'Darwin':
            raise RuntimeError("MacOSCaptureEngine only supports macOS")
        
        # Check if screencapture utility exists
        if not self._check_screencapture_available():
            raise RuntimeError("screencapture utility not found")
        
        logger.info("MacOS capture engine initialized")
    
    def _check_screencapture_available(self) -> bool:
        """Check if screencapture utility is available"""
        try:
            result = subprocess.run(
                ["which", "screencapture"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
    
    async def check_permissions(self) -> bool:
        """
        Check if screen recording permission is granted
        
        Returns:
            True if permission granted, False otherwise
        """
        try:
            # Try a minimal capture to test permissions
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
                temp_path = f.name
            
            process = await asyncio.create_subprocess_exec(
                "screencapture", "-x", "-T", "0", temp_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=10)
            
            # Clean up test file
            try:
                os.unlink(temp_path)
            except FileNotFoundError:
                pass
            
            if process.returncode == 0:
                return True
            else:
                logger.warning(f"Permission check failed: {stderr.decode()}")
                return False
                
        except asyncio.TimeoutError:
            logger.error("Permission check timed out")
            return False
        except Exception as e:
            logger.error(f"Permission check error: {e}")
            return False
    
    def _generate_filename(self, mode: CaptureMode, format: CaptureFormat) -> str:
        """Generate unique filename for capture"""
        timestamp = int(time.time() * 1000)  # milliseconds
        self.capture_count += 1
        return f"flowstate_capture_{mode.value}_{timestamp}_{self.capture_count}.{format.value}"
    
    async def capture_full_screen(
        self, 
        output_path: Optional[str] = None,
        options: Optional[CaptureOptions] = None
    ) -> CaptureResult:
        """
        Capture full screen screenshot
        
        Args:
            output_path: Path to save screenshot (default: temp file)
            options: Capture configuration options
            
        Returns:
            CaptureResult with capture details
        """
        options = options or CaptureOptions()
        
        if output_path is None:
            filename = self._generate_filename(CaptureMode.FULL_SCREEN, options.format)
            output_path = os.path.join(self.temp_dir, filename)
        
        return await self._execute_capture(
            mode=CaptureMode.FULL_SCREEN,
            output_path=output_path,
            options=options
        )
    
    async def capture_window(
        self,
        output_path: Optional[str] = None,
        options: Optional[CaptureOptions] = None
    ) -> CaptureResult:
        """
        Capture active window screenshot
        
        Args:
            output_path: Path to save screenshot
            options: Capture configuration options
            
        Returns:
            CaptureResult with capture details
        """
        options = options or CaptureOptions()
        
        if output_path is None:
            filename = self._generate_filename(CaptureMode.WINDOW, options.format)
            output_path = os.path.join(self.temp_dir, filename)
        
        return await self._execute_capture(
            mode=CaptureMode.WINDOW,
            output_path=output_path,
            options=options,
            extra_flags=["-w"]  # Window capture flag
        )
    
    async def capture_selection(
        self,
        output_path: Optional[str] = None,
        options: Optional[CaptureOptions] = None
    ) -> CaptureResult:
        """
        Capture user-selected area (interactive)
        
        Args:
            output_path: Path to save screenshot
            options: Capture configuration options
            
        Returns:
            CaptureResult with capture details
        """
        options = options or CaptureOptions()
        
        if output_path is None:
            filename = self._generate_filename(CaptureMode.SELECTION, options.format)
            output_path = os.path.join(self.temp_dir, filename)
        
        return await self._execute_capture(
            mode=CaptureMode.SELECTION,
            output_path=output_path,
            options=options,
            extra_flags=["-i"]  # Interactive selection flag
        )
    
    async def capture_display(
        self,
        display_id: int,
        output_path: Optional[str] = None,
        options: Optional[CaptureOptions] = None
    ) -> CaptureResult:
        """
        Capture specific display
        
        Args:
            display_id: Display number to capture
            output_path: Path to save screenshot
            options: Capture configuration options
            
        Returns:
            CaptureResult with capture details
        """
        options = options or CaptureOptions()
        options.display_id = display_id
        
        if output_path is None:
            filename = self._generate_filename(CaptureMode.DISPLAY, options.format)
            output_path = os.path.join(self.temp_dir, filename)
        
        return await self._execute_capture(
            mode=CaptureMode.DISPLAY,
            output_path=output_path,
            options=options
        )
    
    async def _execute_capture(
        self,
        mode: CaptureMode,
        output_path: str,
        options: CaptureOptions,
        extra_flags: Optional[List[str]] = None
    ) -> CaptureResult:
        """
        Execute the actual screencapture command
        
        Args:
            mode: Capture mode
            output_path: Path to save screenshot
            options: Capture options
            extra_flags: Additional command flags
            
        Returns:
            CaptureResult with execution details
        """
        start_time = time.time()
        
        try:
            # Build command
            cmd = ["screencapture"]
            cmd.extend(options.to_flags())
            
            if extra_flags:
                cmd.extend(extra_flags)
            
            cmd.append(output_path)
            
            logger.debug(f"Executing capture command: {' '.join(cmd)}")
            
            # Execute command
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=30)
            
            capture_time_ms = (time.time() - start_time) * 1000
            
            if process.returncode == 0:
                # Success - get file info
                file_size = None
                if os.path.exists(output_path):
                    file_size = os.path.getsize(output_path)
                
                # Update statistics
                self.capture_count += 1
                self.total_capture_time += capture_time_ms
                
                logger.info(f"Capture successful: {mode.value} in {capture_time_ms:.1f}ms")
                
                return CaptureResult(
                    success=True,
                    file_path=output_path,
                    file_size=file_size,
                    capture_time_ms=capture_time_ms,
                    metadata={
                        "mode": mode.value,
                        "format": options.format.value,
                        "command": ' '.join(cmd)
                    }
                )
            else:
                error_msg = stderr.decode().strip()
                logger.error(f"Capture failed: {error_msg}")
                
                # Check for permission error
                if "not authorized" in error_msg.lower():
                    raise PermissionError("Screen recording permission not granted")
                
                return CaptureResult(
                    success=False,
                    capture_time_ms=capture_time_ms,
                    error_message=error_msg
                )
                
        except asyncio.TimeoutError:
            capture_time_ms = (time.time() - start_time) * 1000
            error_msg = f"Capture timed out after {capture_time_ms:.1f}ms"
            logger.error(error_msg)
            
            return CaptureResult(
                success=False,
                capture_time_ms=capture_time_ms,
                error_message=error_msg
            )
            
        except Exception as e:
            capture_time_ms = (time.time() - start_time) * 1000
            error_msg = f"Capture failed with exception: {str(e)}"
            logger.error(error_msg)
            
            return CaptureResult(
                success=False,
                capture_time_ms=capture_time_ms,
                error_message=error_msg
            )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get capture engine statistics"""
        avg_time = self.total_capture_time / max(1, self.capture_count)
        
        return {
            "total_captures": self.capture_count,
            "total_time_ms": self.total_capture_time,
            "average_time_ms": avg_time,
            "temp_directory": self.temp_dir
        }
    
    async def cleanup_temp_files(self, max_age_hours: int = 24) -> int:
        """
        Clean up old temporary capture files
        
        Args:
            max_age_hours: Remove files older than this many hours
            
        Returns:
            Number of files removed
        """
        cleanup_count = 0
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        try:
            temp_path = Path(self.temp_dir)
            for file_path in temp_path.glob("flowstate_capture_*"):
                if file_path.is_file():
                    file_age = current_time - file_path.stat().st_mtime
                    if file_age > max_age_seconds:
                        file_path.unlink()
                        cleanup_count += 1
                        
            if cleanup_count > 0:
                logger.info(f"Cleaned up {cleanup_count} old capture files")
                
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
            
        return cleanup_count


# Convenience functions for common operations
async def quick_screenshot(output_path: Optional[str] = None) -> CaptureResult:
    """Quick full-screen screenshot with default options"""
    engine = MacOSCaptureEngine()
    return await engine.capture_full_screen(output_path)


async def quick_window_screenshot(output_path: Optional[str] = None) -> CaptureResult:
    """Quick window screenshot with default options"""
    engine = MacOSCaptureEngine()
    return await engine.capture_window(output_path)


# Example usage and testing
async def test_capture_engine():
    """Test function to verify capture engine functionality"""
    print("Testing macOS Capture Engine...")
    
    engine = MacOSCaptureEngine()
    
    # Check permissions
    has_permission = await engine.check_permissions()
    print(f"Screen recording permission: {'✅ Granted' if has_permission else '❌ Denied'}")
    
    if not has_permission:
        print("Please grant screen recording permission in System Preferences > Security & Privacy > Privacy > Screen Recording")
        return
    
    # Test full screen capture
    print("Testing full screen capture...")
    result = await engine.capture_full_screen()
    if result.success:
        print(f"✅ Full screen capture: {result.file_path} ({result.file_size} bytes) in {result.capture_time_ms:.1f}ms")
    else:
        print(f"❌ Full screen capture failed: {result.error_message}")
    
    # Test window capture
    print("Testing window capture...")
    result = await engine.capture_window()
    if result.success:
        print(f"✅ Window capture: {result.file_path} ({result.file_size} bytes) in {result.capture_time_ms:.1f}ms")
    else:
        print(f"❌ Window capture failed: {result.error_message}")
    
    # Print statistics
    stats = engine.get_statistics()
    print(f"\nCapture Statistics:")
    print(f"  Total captures: {stats['total_captures']}")
    print(f"  Average time: {stats['average_time_ms']:.1f}ms")
    print(f"  Performance target: <100ms ({'✅ PASS' if stats['average_time_ms'] < 100 else '⚠️ SLOW'})")


if __name__ == "__main__":
    # Run test when executed directly
    asyncio.run(test_capture_engine())
