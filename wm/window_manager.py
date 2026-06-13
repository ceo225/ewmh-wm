"""Main window manager implementation with EWMH compliance."""

import logging
from typing import Dict, List, Optional, Tuple
from collections import defaultdict

try:
    from Xlib import X, Xutil, Xatom, display
    from Xlib.ext import randr
    from Xlib.protocol import event
except ImportError:
    display = None

from wm.ewmh import EWMHCompliant
from wm.taskbar import Taskbar
from wm.window import Window
from wm.layout import LayoutManager


class WindowManager(EWMHCompliant):
    """EWMH-compliant window manager."""
    
    def __init__(self, config: Dict):
        """Initialize the window manager."""
        self.logger = logging.getLogger(__name__)
        self.config = config
        
        self.display = display.Display()
        self.screen = self.display.screen()
        self.root = self.screen.root
        
        super().__init__(self.display, self.root, config)
        
        self.windows: Dict[int, Window] = {}
        self.active_window: Optional[Window] = None
        self.num_workspaces = config['general']['workspaces']
        self.current_workspace = 0
        self.workspaces: Dict[int, List[Window]] = defaultdict(list)
        
        self.layout_manager = LayoutManager(config)
        
        self.taskbar: Optional[Taskbar] = None
        if config['taskbar']['enabled']:
            self.taskbar = Taskbar(self.display, self.screen, self.root, config)
        
        self._setup_event_handlers()
        
        self.logger.info("Window Manager initialized")
    
    def _setup_event_handlers(self) -> None:
        """Setup X11 event handlers."""
        self.root.change_attributes(
            event_mask=(
                X.SubstructureRedirectMask |
                X.SubstructureNotifyMask |
                X.EnterWindowMask |
                X.LeaveWindowMask |
                X.StructureNotifyMask |
                X.PropertyChangeMask
            )
        )
        
        self.logger.debug("Event handlers configured")
    
    def run(self) -> None:
        """Main event loop."""
        self.logger.info("Starting event loop")
        
        try:
            while True:
                event_data = self.display.next_event()
                self._handle_event(event_data)
        except Exception as e:
            self.logger.error(f"Event loop error: {e}", exc_info=True)
            raise
    
    def _handle_event(self, evt: event.AnyEvent) -> None:
        """Handle X11 events."""
        try:
            if evt.type == X.CreateNotify:
                self._handle_create_notify(evt)
            elif evt.type == X.DestroyNotify:
                self._handle_destroy_notify(evt)
            elif evt.type == X.MapRequest:
                self._handle_map_request(evt)
            elif evt.type == X.UnmapNotify:
                self._handle_unmap_notify(evt)
            elif evt.type == X.ConfigureRequest:
                self._handle_configure_request(evt)
            elif evt.type == X.EnterNotify:
                self._handle_enter_notify(evt)
            elif evt.type == X.FocusIn:
                self._handle_focus_in(evt)
            elif evt.type == X.KeyPress:
                self._handle_key_press(evt)
            elif evt.type == X.PropertyNotify:
                self._handle_property_notify(evt)
        except Exception as e:
            self.logger.warning(f"Error handling event {evt.type}: {e}")
    
    def _handle_create_notify(self, evt: event.CreateNotify) -> None:
        """Handle window creation."""
        if evt.override_redirect:
            return
        self.logger.debug(f"CreateNotify: {evt.window.id}")
    
    def _handle_destroy_notify(self, evt: event.DestroyNotify) -> None:
        """Handle window destruction."""
        win_id = evt.window.id
        if win_id in self.windows:
            window = self.windows.pop(win_id)
            self.logger.debug(f"DestroyNotify: {win_id}")
            
            for workspace in self.workspaces.values():
                if window in workspace:
                    workspace.remove(window)
            
            if self.taskbar:
                self.taskbar.remove_window(window)
            
            if self.active_window == window:
                self._focus_next_window()
    
    def _handle_map_request(self, evt: event.MapRequest) -> None:
        """Handle window map request."""
        win_id = evt.window.id
        self.logger.debug(f"MapRequest: {win_id}")
        
        if win_id not in self.windows:
            window = Window(evt.window, self.config)
            self.windows[win_id] = window
            self.workspaces[self.current_workspace].append(window)
            
            if self.taskbar:
                self.taskbar.add_window(window)
        
        window = self.windows[win_id]
        window.map()
        self._apply_layout()
    
    def _handle_unmap_notify(self, evt: event.UnmapNotify) -> None:
        """Handle window unmap."""
        self.logger.debug(f"UnmapNotify: {evt.window.id}")
    
    def _handle_configure_request(self, evt: event.ConfigureRequest) -> None:
        """Handle window configure request."""
        win_id = evt.window.id
        self.logger.debug(f"ConfigureRequest: {win_id}")
        
        if win_id in self.windows:
            window = self.windows[win_id]
            window.configure(evt)
        else:
            evt.window.configure_window(**self._build_configure_args(evt))
    
    def _handle_enter_notify(self, evt: event.EnterNotify) -> None:
        """Handle mouse enter (for sloppy focus)."""
        if self.config['general']['focus_model'] == 'sloppy':
            win_id = evt.window.id
            if win_id in self.windows:
                self.focus_window(self.windows[win_id])
    
    def _handle_focus_in(self, evt: event.FocusIn) -> None:
        """Handle focus in."""
        self.logger.debug(f"FocusIn: {evt.window.id}")
    
    def _handle_key_press(self, evt: event.KeyPress) -> None:
        """Handle keyboard input."""
        keysym = self.display.keycode_to_keysym(evt.detail, 0)
        self.logger.debug(f"KeyPress: {keysym}")
    
    def _handle_property_notify(self, evt: event.PropertyNotify) -> None:
        """Handle property changes."""
        self.logger.debug(f"PropertyNotify: {evt.atom}")
    
    def focus_window(self, window: Window) -> None:
        """Set focus to a window."""
        if window:
            window.focus()
            self.active_window = window
            self.logger.debug(f"Focused window: {window.window.id}")
    
    def _focus_next_window(self) -> None:
        """Focus the next available window."""
        workspace_windows = self.workspaces[self.current_workspace]
        if workspace_windows:
            current_idx = 0
            if self.active_window in workspace_windows:
                current_idx = workspace_windows.index(self.active_window)
            next_idx = (current_idx + 1) % len(workspace_windows)
            self.focus_window(workspace_windows[next_idx])
    
    def switch_workspace(self, workspace: int) -> None:
        """Switch to a different workspace."""
        if 0 <= workspace < self.num_workspaces:
            for window in self.workspaces[self.current_workspace]:
                window.unmap()
            
            self.current_workspace = workspace
            for window in self.workspaces[self.current_workspace]:
                window.map()
            
            self.logger.info(f"Switched to workspace {workspace}")
            self._apply_layout()
    
    def _apply_layout(self) -> None:
        """Apply current layout to visible windows."""
        workspace_windows = self.workspaces[self.current_workspace]
        if workspace_windows:
            geometry = self._get_workspace_geometry()
            self.layout_manager.apply_layout(workspace_windows, geometry)
    
    def _get_workspace_geometry(self) -> Tuple[int, int, int, int]:
        """Get available workspace geometry considering taskbar."""
        x, y = 0, 0
        width = self.screen.width_in_pixels
        height = self.screen.height_in_pixels
        
        if self.taskbar:
            if self.config['taskbar']['position'] == 'bottom':
                height -= self.config['taskbar']['height']
            elif self.config['taskbar']['position'] == 'top':
                y += self.config['taskbar']['height']
                height -= self.config['taskbar']['height']
        
        return (x, y, width, height)
    
    def _build_configure_args(self, evt: event.ConfigureRequest) -> Dict:
        """Build configure arguments from event."""
        args = {}
        if evt.value_mask & X.CWX:
            args['x'] = evt.x
        if evt.value_mask & X.CWY:
            args['y'] = evt.y
        if evt.value_mask & X.CWWidth:
            args['width'] = evt.width
        if evt.value_mask & X.CWHeight:
            args['height'] = evt.height
        if evt.value_mask & X.CWBorderWidth:
            args['border_width'] = evt.border_width
        if evt.value_mask & X.CWSibling:
            args['sibling'] = evt.sibling
        if evt.value_mask & X.CWStackMode:
            args['stack_mode'] = evt.stack_mode
        return args
    
    def cleanup(self) -> None:
        """Clean up before shutdown."""
        if self.taskbar:
            self.taskbar.close()
        
        for window in list(self.windows.values()):
            try:
                window.close()
            except Exception as e:
                self.logger.warning(f"Error closing window: {e}")
        
        self.logger.info("Window manager cleaned up")
