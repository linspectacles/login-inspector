"""Login Inspector — read-only systemd-logind inspection applet."""

from .login_inspector.applet import create_applet, run_standalone

__all__ = ["create_applet", "run_standalone"]
__version__ = "0.0.12"
