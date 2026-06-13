"""Window representation and management."""

import logging
from typing import Dict, Optional, Tuple

try:
    from Xlib import X, Xutil, Xatom
except ImportError:
    X = None


class Window:
    """Represents a managed window."""
    
    def __init__(self, window, config: Dict):
        """Initialize a window."""
        self.logger = logging.getLogger(__name__)
        self.window = window
        self.config = config
        self.id = window.id
        self.name = self._get_window_name()
        self.floating = False
        self.maximized = False
        self.fullscreen = False
        self.geometry: Tuple[int, int, int, int] = (0, 0, 100, 100)
    
    def _get_window_name(self) -> str:
        """Get window name from WM_NAME property."""
        try:
            prop = self.window.get_full_property(Xatom.WM_NAME, Xatom.STRING)
            if prop:
                return prop.value.decode('utf-8', errors='ignore')
        except Exception as e:
            self.logger.debug(f"Failed to get window name: {e}")
        return "Unknown"
    
    def map(self) -> None:
        """Map the window (make it visible)."""
        try:
            self.window.map()
            self.logger.debug(f"Mapped window: {self.id}")
        except Exception as e:
            self.logger.warning(f"Failed to map window {self.id}: {e}")
    
    def unmap(self) -> None:
        """Unmap the window (hide it)."""
        try:
            self.window.unmap()
            self.logger.debug(f"Unmapped window: {self.id}")
        except Exception as e:
            self.logger.warning(f"Failed to unmap window {self.id}: {e}")
    
    def focus(self) -> None:
        """Set focus to this window."""
        try:
            self.window.set_input_focus(X.RevertToPointerRoot, X.CurrentTime)
            self.window.raise_window()
            self.logger.debug(f"Focused window: {self.id}")
        except Exception as e:
            self.logger.warning(f"Failed to focus window {self.id}: {e}")
    
    def close(self) -> None:
        """Close the window."""
        try:
            self.window.destroy()
            self.logger.debug(f"Closed window: {self.id}")
        except Exception as e:
            self.logger.warning(f"Failed to close window {self.id}: {e}")
    
    def move(self, x: int, y: int) -> None:
        """Move window to position."""
        try:
            self.window.configure_window(x=x, y=y)
            self.geometry = (x, y, self.geometry[2], self.geometry[3])
            self.logger.debug(f"Moved window {self.id} to ({x}, {y})")
        except Exception as e:
            self.logger.warning(f"Failed to move window {self.id}: {e}")
    
    def resize(self, width: int, height: int) -> None:
        """Resize window."""
        try:
            self.window.configure_window(width=width, height=height)
            self.geometry = (self.geometry[0], self.geometry[1], width, height)
            self.logger.debug(f"Resized window {self.id} to {width}x{height}")
        except Exception as e:
            self.logger.warning(f"Failed to resize window {self.id}: {e}")
    
    def configure(self, geometry: Tuple[int, int, int, int]) -> None:
        """Configure window with geometry."""
        try:
            x, y, width, height = geometry
            self.window.configure_window(x=x, y=y, width=width, height=height)
            self.geometry = geometry
            self.logger.debug(f"Configured window {self.id}: {geometry}")
        except Exception as e:
            self.logger.warning(f"Failed to configure window {self.id}: {e}")
    
    def set_border(self, color: int, width: int) -> None:
        """Set window border."""
        try:
            self.window.configure_window(
                border_pixel=color,
                border_width=width
            )
            self.logger.debug(f"Set border for window {self.id}")
        except Exception as e:
            self.logger.warning(f"Failed to set border for window {self.id}: {e}")
    
    def toggle_floating(self) -> None:
        """Toggle floating state."""
        self.floating = not self.floating
        self.logger.debug(f"Window {self.id} floating: {self.floating}")
    
    def toggle_maximize(self) -> None:
        """Toggle maximized state."""
        self.maximized = not self.maximized
        self.logger.debug(f"Window {self.id} maximized: {self.maximized}")
    
    def toggle_fullscreen(self) -> None:
        """Toggle fullscreen state."""
        self.fullscreen = not self.fullscreen
        self.logger.debug(f"Window {self.id} fullscreen: {self.fullscreen}")
    
    def __repr__(self) -> str:
        """String representation."""
        return f"Window(id={self.id}, name='{self.name}')"
