"""Layout management for windows."""

import logging
from typing import List, Tuple, Dict
from abc import ABC, abstractmethod

from wm.window import Window


class Layout(ABC):
    """Abstract base class for layouts."""
    
    @abstractmethod
    def apply(self, windows: List[Window], geometry: Tuple[int, int, int, int]) -> None:
        """Apply layout to windows."""
        pass


class TileLayout(Layout):
    """Tiling layout - splits screen vertically."""
    
    def apply(self, windows: List[Window], geometry: Tuple[int, int, int, int]) -> None:
        """Apply tiling layout."""
        if not windows:
            return
        
        x, y, width, height = geometry
        n = len(windows)
        
        master_width = width // 2
        slave_width = width - master_width
        slave_height = height // (n - 1) if n > 1 else height
        
        windows[0].configure((x, y, master_width, height))
        
        for i, window in enumerate(windows[1:], 1):
            slave_x = x + master_width
            slave_y = y + (i - 1) * slave_height
            window.configure((slave_x, slave_y, slave_width, slave_height))


class FloatingLayout(Layout):
    """Floating layout - windows stay in their requested positions."""
    
    def apply(self, windows: List[Window], geometry: Tuple[int, int, int, int]) -> None:
        """Apply floating layout."""
        pass


class FullscreenLayout(Layout):
    """Fullscreen layout - active window takes full space."""
    
    def apply(self, windows: List[Window], geometry: Tuple[int, int, int, int]) -> None:
        """Apply fullscreen layout."""
        if not windows:
            return
        
        x, y, width, height = geometry
        
        windows[0].configure((x, y, width, height))
        
        for window in windows[1:]:
            window.unmap()


class GridLayout(Layout):
    """Grid layout - arrange windows in a grid."""
    
    def apply(self, windows: List[Window], geometry: Tuple[int, int, int, int]) -> None:
        """Apply grid layout."""
        if not windows:
            return
        
        import math
        
        x, y, width, height = geometry
        n = len(windows)
        cols = math.ceil(math.sqrt(n))
        rows = math.ceil(n / cols)
        
        cell_width = width // cols
        cell_height = height // rows
        
        for i, window in enumerate(windows):
            col = i % cols
            row = i // cols
            
            wx = x + col * cell_width
            wy = y + row * cell_height
            
            w = cell_width if col < cols - 1 else width - col * cell_width
            h = cell_height if row < rows - 1 else height - row * cell_height
            
            window.configure((wx, wy, w, h))


class LayoutManager:
    """Manages window layouts."""
    
    LAYOUTS = {
        'tile': TileLayout,
        'floating': FloatingLayout,
        'fullscreen': FullscreenLayout,
        'grid': GridLayout,
    }
    
    def __init__(self, config: Dict):
        """Initialize layout manager."""
        self.logger = logging.getLogger(__name__)
        self.config = config
        self.current_layout = config['layouts']['default']
    
    def apply_layout(self, windows: List[Window], geometry: Tuple[int, int, int, int]) -> None:
        """Apply current layout to windows."""
        if self.current_layout not in self.LAYOUTS:
            self.logger.warning(f"Unknown layout: {self.current_layout}")
            return
        
        layout_class = self.LAYOUTS[self.current_layout]
        layout = layout_class()
        layout.apply(windows, geometry)
        self.logger.debug(f"Applied {self.current_layout} layout to {len(windows)} windows")
    
    def switch_layout(self, layout_name: str) -> None:
        """Switch to a different layout."""
        if layout_name in self.LAYOUTS:
            self.current_layout = layout_name
            self.logger.info(f"Switched to {layout_name} layout")
        else:
            self.logger.warning(f"Unknown layout: {layout_name}")
