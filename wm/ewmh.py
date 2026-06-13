"""EWMH (Extended Window Manager Hints) compliance."""

import logging
from typing import Dict, List

try:
    from Xlib import X, Xutil, Xatom
    from Xlib.display import Display
except ImportError:
    Display = None


class EWMHCompliant:
    """Provides EWMH compliance for the window manager."""
    
    EWMH_ATOMS = [
        "_NET_SUPPORTED",
        "_NET_CLIENT_LIST",
        "_NET_CLIENT_LIST_STACKING",
        "_NET_NUMBER_OF_DESKTOPS",
        "_NET_DESKTOP_GEOMETRY",
        "_NET_DESKTOP_VIEWPORT",
        "_NET_CURRENT_DESKTOP",
        "_NET_DESKTOP_NAMES",
        "_NET_ACTIVE_WINDOW",
        "_NET_WORKAREA",
        "_NET_SUPPORTING_WM_CHECK",
        "_NET_WM_NAME",
        "_NET_WM_PID",
        "_NET_WM_WINDOW_TYPE",
        "_NET_WM_STATE",
        "_NET_WM_STATE_MAXIMIZED_VERT",
        "_NET_WM_STATE_MAXIMIZED_HORZ",
        "_NET_WM_STATE_HIDDEN",
        "_NET_WM_STATE_FULLSCREEN",
        "_NET_WM_ALLOWED_ACTIONS",
        "_NET_CLOSE_WINDOW",
        "_NET_MOVERESIZE_WINDOW",
    ]
    
    def __init__(self, display: 'Display', root: 'Window', config: Dict):
        """Initialize EWMH compliance."""
        self.logger = logging.getLogger(__name__)
        self.display = display
        self.root = root
        self.config = config
        
        self.atoms = {}
        for atom_name in self.EWMH_ATOMS:
            try:
                self.atoms[atom_name] = display.intern_atom(atom_name)
            except Exception as e:
                self.logger.warning(f"Failed to intern atom {atom_name}: {e}")
        
        self._setup_ewmh_support()
        self.logger.info("EWMH compliance initialized")
    
    def _setup_ewmh_support(self) -> None:
        """Setup EWMH support window and properties."""
        try:
            support_win = self.root.create_window(
                0, 0, 1, 1,
                border_width=0,
                background_pixmap=X.ParentRelative,
                window_type=X.InputOnly
            )
            
            self.root.change_property(
                self.atoms['_NET_SUPPORTING_WM_CHECK'],
                Xatom.WINDOW,
                32,
                [support_win.id]
            )
            
            support_win.change_property(
                self.atoms['_NET_SUPPORTING_WM_CHECK'],
                Xatom.WINDOW,
                32,
                [support_win.id]
            )
            
            wm_name = b"EWMH Window Manager"
            support_win.change_property(
                self.atoms['_NET_WM_NAME'],
                Xatom.STRING,
                8,
                wm_name
            )
            
            supported = [self.atoms.get(atom, 0) for atom in self.EWMH_ATOMS]
            self.root.change_property(
                self.atoms['_NET_SUPPORTED'],
                Xatom.ATOM,
                32,
                supported
            )
            
            num_desktops = self.config['general']['workspaces']
            self.root.change_property(
                self.atoms['_NET_NUMBER_OF_DESKTOPS'],
                Xatom.CARDINAL,
                32,
                [num_desktops]
            )
            
            names = "\0".join([f"Workspace {i+1}" for i in range(num_desktops)])
            self.root.change_property(
                self.atoms['_NET_DESKTOP_NAMES'],
                Xatom.UTF8_STRING,
                8,
                names.encode('utf-8')
            )
            
            self.logger.debug("EWMH support window configured")
        except Exception as e:
            self.logger.error(f"Error setting up EWMH support: {e}")
    
    def set_active_window(self, window_id: int) -> None:
        """Set the active window property."""
        try:
            self.root.change_property(
                self.atoms['_NET_ACTIVE_WINDOW'],
                Xatom.WINDOW,
                32,
                [window_id]
            )
        except Exception as e:
            self.logger.warning(f"Failed to set active window: {e}")
    
    def update_client_list(self, window_ids: List[int]) -> None:
        """Update the client window list."""
        try:
            self.root.change_property(
                self.atoms['_NET_CLIENT_LIST'],
                Xatom.WINDOW,
                32,
                window_ids
            )
        except Exception as e:
            self.logger.warning(f"Failed to update client list: {e}")
