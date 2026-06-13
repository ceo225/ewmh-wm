"""Editable taskbar implementation."""

import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

try:
    from Xlib import X, Xutil, Xatom, Xext
except ImportError:
    X = None

from wm.window import Window


@dataclass
class TaskbarButton:
    """Represents a button on the taskbar."""
    window: Optional[Window]
    label: str
    x: int
    y: int
    width: int
    height: int
    active: bool = False


class Taskbar:
    """Editable taskbar for window management."""
    
    def __init__(self, display, screen, root, config: Dict):
        """Initialize the taskbar."""
        self.logger = logging.getLogger(__name__)
        self.display = display
        self.screen = screen
        self.root = root
        self.config = config
        
        self.buttons: List[TaskbarButton] = []
        self.taskbar_window: Optional[object] = None
        self.editable_mode = config['taskbar']['editable']
        
        self._create_taskbar()
        self.logger.info("Taskbar initialized")
    
    def _create_taskbar(self) -> None:
        """Create the taskbar window."""
        try:
            taskbar_height = self.config['taskbar']['height']
            taskbar_width = self.screen.width_in_pixels
            
            if self.config['taskbar']['position'] == 'bottom':
                y = self.screen.height_in_pixels - taskbar_height
            else:
                y = 0
            
            self.taskbar_window = self.root.create_window(
                0, y, taskbar_width, taskbar_height,
                border_width=0,
                background_pixel=self._get_color(self.config['taskbar']['background_color']),
                event_mask=(
                    X.ExposureMask |
                    X.ButtonPressMask |
                    X.ButtonReleaseMask |
                    X.PointerMotionMask |
                    X.Button1MotionMask
                )
            )
            
            self.taskbar_window.set_wm_class('taskbar', 'Taskbar')
            
            self.taskbar_window.map()
            self.logger.debug("Taskbar window created")
        except Exception as e:
            self.logger.error(f"Failed to create taskbar: {e}")
    
    def add_window(self, window: Window) -> None:
        """Add a window button to the taskbar."""
        try:
            label = window.name[:20]
            button_width = min(150, self.screen.width_in_pixels // 10)
            button_height = self.config['taskbar']['height'] - 4
            
            x = len(self.buttons) * button_width + 5
            y = 2
            
            button = TaskbarButton(
                window=window,
                label=label,
                x=x,
                y=y,
                width=button_width,
                height=button_height
            )
            
            self.buttons.append(button)
            self.logger.debug(f"Added window to taskbar: {window.name}")
            self._redraw()
        except Exception as e:
            self.logger.warning(f"Failed to add window to taskbar: {e}")
    
    def remove_window(self, window: Window) -> None:
        """Remove a window button from the taskbar."""
        self.buttons = [b for b in self.buttons if b.window != window]
        self.logger.debug(f"Removed window from taskbar: {window.name}")
        self._redraw()
    
    def update_window_label(self, window: Window, new_label: str) -> None:
        """Update a window's taskbar label (for editing)."""
        for button in self.buttons:
            if button.window == window:
                button.label = new_label[:20]
                self.logger.debug(f"Updated taskbar label: {new_label}")
                self._redraw()
                break
    
    def _redraw(self) -> None:
        """Redraw the taskbar."""
        try:
            if not self.taskbar_window:
                return
            
            taskbar_gc = self.screen.root.create_gc(
                foreground=self._get_color(self.config['taskbar']['background_color']),
                background=self._get_color(self.config['taskbar']['background_color'])
            )
            
            self.taskbar_window.fill_rectangle(
                taskbar_gc,
                0, 0,
                self.screen.width_in_pixels,
                self.config['taskbar']['height']
            )
            
            for button in self.buttons:
                self._draw_button(button, taskbar_gc)
            
            self.logger.debug(f"Taskbar redrawn with {len(self.buttons)} buttons")
        except Exception as e:
            self.logger.warning(f"Failed to redraw taskbar: {e}")
    
    def _draw_button(self, button: TaskbarButton, gc) -> None:
        """Draw a single taskbar button."""
        try:
            bg_color = self._get_color("#0087bd" if button.active else "#333333")
            button_gc = self.screen.root.create_gc(
                foreground=bg_color,
                background=self._get_color(self.config['taskbar']['background_color'])
            )
            
            self.taskbar_window.fill_rectangle(
                button_gc,
                button.x, button.y,
                button.width, button.height
            )
            
            border_gc = self.screen.root.create_gc(
                foreground=self._get_color("#555555")
            )
            
            self.taskbar_window.poly_line(
                border_gc,
                X.CoordModeOrigin,
                [
                    (button.x, button.y),
                    (button.x + button.width, button.y),
                    (button.x + button.width, button.y + button.height),
                    (button.x, button.y + button.height),
                    (button.x, button.y)
                ]
            )
            
            text_gc = self.screen.root.create_gc(
                foreground=self._get_color(self.config['taskbar']['text_color'])
            )
            
            self.taskbar_window.draw_text_string(
                text_gc,
                button.x + 5, button.y + 15,
                button.label.encode('utf-8')
            )
        except Exception as e:
            self.logger.debug(f"Error drawing button: {e}")
    
    def _get_color(self, color_hex: str) -> int:
        """Convert hex color to X11 pixel value."""
        try:
            color_hex = color_hex.lstrip('#')
            
            r = int(color_hex[0:2], 16)
            g = int(color_hex[2:4], 16)
            b = int(color_hex[4:6], 16)
            
            cmap = self.screen.default_colormap
            color = cmap.alloc_color(r * 256, g * 256, b * 256)
            return color.pixel
        except Exception as e:
            self.logger.debug(f"Failed to allocate color {color_hex}: {e}")
            return self.screen.black_pixel
    
    def close(self) -> None:
        """Close the taskbar."""
        try:
            if self.taskbar_window:
                self.taskbar_window.destroy()
            self.logger.info("Taskbar closed")
        except Exception as e:
            self.logger.warning(f"Error closing taskbar: {e}")
