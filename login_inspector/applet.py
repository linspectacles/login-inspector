#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# LinSpectacles - Linux Inspection Suite
# Copyright (C) 2026 brunonlinespace
# GPL-3.0-or-later

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QSettings, Qt, QUrl
from PyQt6.QtGui import QColor, QFont, QKeySequence, QPixmap, QShortcut, QTextCharFormat, QTextCursor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ._support import (
    MetadataHighlighter,
    STANDALONE_STYLESHEET,
    apply_metadata_font,
    export_records_dialog,
    metadata_font_qss,
)
from .login1 import Login1Error, Login1Provider

APPLET_ID = "linspectacles-login-inspector"
APPLET_NAME = "Login Inspector"
APPLET_VERSION = "0.0.12"
APPLET_AUTHOR = "brunonlinespace"
APPLET_EDITOR = "brunonlinespace"
APPLET_PUBLISHER = "brunonlinespace"
APPLET_ORGANIZATION_ID = "linspectacles"
APPLET_ORGANIZATION_URL = "https://github.com/linspectacles/"
APPLET_REPOSITORY = "https://github.com/linspectacles/login-inspector"

SERVICE = "org.freedesktop.login1"
MANAGER_PATH = "/org/freedesktop/login1"

SESSION_IFACE = "org.freedesktop.login1.Session"
USER_IFACE = "org.freedesktop.login1.User"
SEAT_IFACE = "org.freedesktop.login1.Seat"
MANAGER_IFACE = "org.freedesktop.login1.Manager"

INVENTORIES = ("sessions", "users", "seats")

COLUMNS = {
    "sessions": [
        ("session", "Session", 90, "left", True),
        ("user", "User", 150, "left", True),
        ("uid", "UID", 90, "right", True),
        ("type", "Type", 100, "left", True),
        ("class", "Class", 110, "left", True),
        ("state", "State", 100, "left", True),
        ("seat", "Seat", 100, "left", True),
        ("tty", "TTY", 110, "left", True),
        ("remote", "Remote", 90, "left", True),
        ("since", "Since", 155, "left", True),
        ("active", "Active", 80, "left", False),
        ("vt", "VT", 70, "right", False),
        ("display", "Display", 100, "left", False),
        ("desktop", "Desktop", 120, "left", False),
        ("service", "Service", 120, "left", False),
        ("remote_host", "Remote Host", 180, "left", False),
        ("remote_user", "Remote User", 140, "left", False),
        ("leader_pid", "Leader PID", 100, "right", False),
        ("scope", "Scope", 150, "left", False),
        ("audit_id", "Audit ID", 90, "right", False),
        ("idle", "Idle", 80, "left", False),
        ("locked", "Locked", 80, "left", False),
        ("can_idle", "Can Idle", 90, "left", False),
        ("can_lock", "Can Lock", 90, "left", False),
    ],
    "users": [
        ("user", "User", 170, "left", True),
        ("uid", "UID", 90, "right", True),
        ("state", "State", 110, "left", True),
        ("sessions_count", "Sessions", 90, "right", True),
        ("display_session", "Display", 100, "left", True),
        ("linger", "Linger", 80, "left", True),
        ("idle", "Idle", 80, "left", True),
        ("since", "Since", 155, "left", True),
        ("gid", "GID", 90, "right", False),
        ("runtime_path", "Runtime Path", 180, "left", False),
        ("service", "Service", 150, "left", False),
        ("slice", "Slice", 150, "left", False),
        ("idle_since", "Idle Since", 155, "left", False),
    ],
    "seats": [
        ("seat", "Seat", 150, "left", True),
        ("active_session", "Active Session", 120, "left", True),
        ("sessions_count", "Sessions", 90, "right", True),
        ("can_tty", "TTY", 80, "left", True),
        ("can_graphical", "Graphical", 100, "left", True),
        ("idle", "Idle", 80, "left", True),
        ("idle_since", "Idle Since", 155, "left", False),
    ],
}

KNOWN_PROPERTIES = {
    "sessions": {
        "Id", "User", "Name", "Timestamp", "TimestampMonotonic", "VTNr", "Seat", "TTY",
        "Display", "Remote", "RemoteHost", "RemoteUser", "ExtraDeviceAccess", "Service",
        "Desktop", "Scope", "Leader", "LeaderPIDFDId", "Audit", "Type", "Class", "Active",
        "State", "IdleHint", "IdleSinceHint", "IdleSinceHintMonotonic", "CanIdle", "CanLock",
        "LockedHint",
    },
    "users": {
        "UID", "GID", "Name", "Timestamp", "TimestampMonotonic", "RuntimePath", "Service",
        "Slice", "Display", "State", "Sessions", "IdleHint", "IdleSinceHint",
        "IdleSinceHintMonotonic", "Linger",
    },
    "seats": {
        "Id", "ActiveSession", "CanTTY", "CanGraphical", "Sessions", "IdleHint",
        "IdleSinceHint", "IdleSinceHintMonotonic",
    },
}

MANAGER_PROPERTY_GROUPS = [
    ("SESSION POLICY", [
        ("NAutoVTs", "Automatic VTs", "count"),
        ("KillOnlyUsers", "Kill Only Users", "generic"),
        ("KillExcludeUsers", "Kill Exclude Users", "generic"),
        ("KillUserProcesses", "Kill User Processes", "bool"),
        ("RemoveIPC", "Remove IPC", "bool"),
        ("UserStopDelayUSec", "User Stop Delay", "duration"),
        ("StopIdleSessionUSec", "Stop Idle Session After", "duration"),
        ("SessionsMax", "Session Limit", "count"),
        ("NCurrentSessions", "Current Sessions", "count"),
    ]),
    ("IDLE & INHIBITION", [
        ("IdleHint", "Idle Hint", "bool"),
        ("IdleSinceHint", "Idle Since", "timestamp"),
        ("IdleSinceHintMonotonic", "Idle Since (Monotonic µs)", "number"),
        ("IdleAction", "Idle Action", "text"),
        ("IdleActionUSec", "Idle Action Delay", "duration"),
        ("BlockInhibited", "Block Inhibited", "text"),
        ("BlockWeakInhibited", "Block-Weak Inhibited", "text"),
        ("DelayInhibited", "Delay Inhibited", "text"),
        ("InhibitDelayMaxUSec", "Maximum Inhibit Delay", "duration"),
        ("InhibitorsMax", "Inhibitor Limit", "count"),
        ("NCurrentInhibitors", "Current Inhibitors", "count"),
    ]),
    ("POWER & LID HANDLING", [
        ("SleepOperation", "Sleep Operations", "generic"),
        ("HandlePowerKey", "Power Key", "text"),
        ("HandlePowerKeyLongPress", "Power Key Long Press", "text"),
        ("HandleRebootKey", "Reboot Key", "text"),
        ("HandleRebootKeyLongPress", "Reboot Key Long Press", "text"),
        ("HandleSuspendKey", "Suspend Key", "text"),
        ("HandleSuspendKeyLongPress", "Suspend Key Long Press", "text"),
        ("HandleHibernateKey", "Hibernate Key", "text"),
        ("HandleHibernateKeyLongPress", "Hibernate Key Long Press", "text"),
        ("HandleLidSwitch", "Lid Switch", "text"),
        ("HandleLidSwitchExternalPower", "Lid Switch on External Power", "text"),
        ("HandleLidSwitchDocked", "Lid Switch while Docked", "text"),
        ("HandleSecureAttentionKey", "Secure Attention Key", "text"),
        ("HoldoffTimeoutUSec", "Lid/Suspend Holdoff", "duration"),
        ("Docked", "Docked", "bool"),
        ("LidClosed", "Lid Closed", "bool"),
        ("OnExternalPower", "External Power", "bool"),
    ]),
    ("SHUTDOWN & REBOOT", [
        ("PreparingForShutdown", "Preparing for Shutdown", "bool"),
        ("PreparingForShutdownWithMetadata", "Shutdown Preparation Metadata", "generic"),
        ("PreparingForSleep", "Preparing for Sleep", "bool"),
        ("ScheduledShutdown", "Scheduled Shutdown", "scheduled"),
        ("DesignatedMaintenanceTime", "Designated Maintenance Time", "text"),
        ("RebootParameter", "Reboot Parameter", "text"),
        ("RebootToFirmwareSetup", "Reboot to Firmware Setup", "bool"),
        ("RebootToBootLoaderMenu", "Boot Loader Menu Timeout", "duration"),
        ("RebootToBootLoaderEntry", "Boot Loader Entry", "text"),
        ("BootLoaderEntries", "Available Boot Loader Entries", "generic"),
        ("EnableWallMessages", "Wall Messages Enabled", "bool"),
        ("WallMessage", "Wall Message", "text"),
    ]),
    ("RUNTIME DIRECTORIES", [
        ("RuntimeDirectorySize", "Runtime Directory Size Limit", "bytes"),
        ("RuntimeDirectoryInodesMax", "Runtime Directory Inode Limit", "count"),
    ]),
]

MANAGER_KNOWN_PROPERTIES = {key for _section, fields in MANAGER_PROPERTY_GROUPS for key, _label, _kind in fields}


DEFAULT_SORT = {
    "sessions": ("session", False),
    "users": ("user", False),
    "seats": ("seat", False),
}


def _bool_text(value: Any) -> str:
    if value is None:
        return "Unavailable"
    return "Yes" if bool(value) else "No"


def _nonempty(value: Any, *, none_text="Not reported") -> str:
    if value is None:
        return "Unavailable"
    if isinstance(value, str) and value == "":
        return none_text
    if isinstance(value, str) and value == "/":
        return "None reported"
    return str(value)


def _timestamp_text(value: Any) -> str:
    if value is None:
        return "Unavailable"
    try:
        usec = int(value)
    except (TypeError, ValueError):
        return str(value)
    if usec == 0:
        return "0"
    try:
        return datetime.fromtimestamp(usec / 1_000_000).astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    except (OverflowError, OSError, ValueError):
        return str(usec)


def _compact_timestamp(value: Any) -> str:
    if value is None:
        return "Unavailable"
    try:
        usec = int(value)
    except (TypeError, ValueError):
        return str(value)
    if usec == 0:
        return "0"
    try:
        return datetime.fromtimestamp(usec / 1_000_000).astimezone().strftime("%Y-%m-%d %H:%M")
    except (OverflowError, OSError, ValueError):
        return str(usec)


def _pair(value: Any) -> tuple[Any, str]:
    if isinstance(value, (tuple, list)) and len(value) >= 2:
        return value[0], str(value[1])
    return "", ""


def _pairs(value: Any) -> list[tuple[str, str]]:
    out = []
    if not isinstance(value, list):
        return out
    for item in value:
        if isinstance(item, (tuple, list)) and len(item) >= 2:
            out.append((str(item[0]), str(item[1])))
    return out


def _natural_key(value: Any):
    text = str(value or "")
    parts = re.split(r"(\d+)", text.lower())
    return tuple(int(part) if part.isdigit() else part for part in parts)


def _generic_value(value: Any) -> str:
    if value is None:
        return "Unavailable"
    if value is False:
        return "No"
    if value is True:
        return "Yes"
    if value == "":
        return "Not reported"
    if isinstance(value, dict):
        if not value:
            return "None reported"
        return "; ".join(f"{k}={_generic_value(v)}" for k, v in value.items())
    if isinstance(value, (list, tuple)):
        if not value:
            return "None reported"
        return "; ".join(_generic_value(v) for v in value)
    return str(value)


def _duration_text(value: Any) -> str:
    if value is None:
        return "Unavailable"
    try:
        usec = int(value)
    except (TypeError, ValueError):
        return str(value)
    if usec == 0:
        return "0"
    if usec == (1 << 64) - 1:
        return "infinity"
    seconds = usec / 1_000_000
    if seconds < 1:
        return f"{usec} µs"
    if seconds < 60:
        return f"{seconds:g} s"
    minutes = seconds / 60
    if minutes < 60:
        return f"{minutes:g} min"
    hours = minutes / 60
    if hours < 24:
        return f"{hours:g} h"
    return f"{hours / 24:g} d"


def _bytes_text(value: Any) -> str:
    if value is None:
        return "Unavailable"
    try:
        number = int(value)
    except (TypeError, ValueError):
        return str(value)
    if number == 0:
        return "0 B"
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    size = float(number)
    index = 0
    while size >= 1024 and index < len(units) - 1:
        size /= 1024
        index += 1
    return f"{size:.2f} {units[index]} ({number} B)" if index else f"{number} B"


def _scheduled_shutdown_text(value: Any) -> str:
    if value is None:
        return "Unavailable"
    if isinstance(value, (tuple, list)) and len(value) >= 2:
        action, when = value[0], value[1]
        when_i = int(when or 0)
        if (action in {None, ""}) and when_i == 0:
            return "None scheduled"
        when_text = "next maintenance window" if when_i == (1 << 64) - 1 else _timestamp_text(when_i)
        return f"{_nonempty(action, none_text='Not reported')} — {when_text}"
    return _generic_value(value)


def _manager_value(value: Any, kind: str) -> str:
    if kind == "bool":
        return _bool_text(value)
    if kind == "timestamp":
        return _timestamp_text(value)
    if kind == "duration":
        return _duration_text(value)
    if kind == "bytes":
        return _bytes_text(value)
    if kind in {"count", "number"}:
        return "Unavailable" if value is None else str(value)
    if kind == "scheduled":
        return _scheduled_shutdown_text(value)
    if kind == "text":
        return _nonempty(value)
    return _generic_value(value)


def _setting_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(x) for x in value]
    text = str(value)
    if not text:
        return []
    return [part for part in text.split("|") if part]


class SortItem(QTableWidgetItem):
    def __init__(self, text: str, sort_value: Any):
        super().__init__(text)
        self.sort_value = sort_value

    def __lt__(self, other):
        if isinstance(other, SortItem):
            try:
                return self.sort_value < other.sort_value
            except Exception:
                pass
        return super().__lt__(other)


class ManagerDetailsDialog(QDialog):
    """Read-only snapshot of org.freedesktop.login1.Manager properties."""

    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.setWindowTitle("Manager Details — Login Inspector")
        self.resize(860, 720)
        self._acquired_at: datetime | None = None
        self._properties: dict[str, Any] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        title = QLabel("systemd-logind Manager")
        font = title.font(); font.setBold(True); font.setPointSize(max(font.pointSize(), 12)); title.setFont(font)
        root.addWidget(title)

        note = QLabel(
            "Read-only properties reported by org.freedesktop.login1.Manager. "
            "This view does not call login-management control methods or request privilege."
        )
        note.setWordWrap(True)
        root.addWidget(note)

        self.details = QTextEdit()
        self.details.setReadOnly(True)
        self.details.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        self._metadata_font = QFont(owner._metadata_font)
        self.details.setFont(self._metadata_font)
        self.details.document().setDefaultFont(self._metadata_font)
        self.details.setCurrentFont(self._metadata_font)
        self._key_format = QTextCharFormat()
        self._key_format.setForeground(QColor("#9cdcfe"))
        self._key_format.setFontWeight(600)
        self._value_format = QTextCharFormat()
        self._value_format.setForeground(QColor("#dcdcdc"))
        root.addWidget(self.details, 1)

        self.status = QLabel("Ready.")
        sf = self.status.font(); sf.setItalic(True); self.status.setFont(sf)
        root.addWidget(self.status)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        self.refresh_btn = buttons.addButton("Refresh", QDialogButtonBox.ButtonRole.ActionRole)
        self.refresh_btn.clicked.connect(self.refresh_manager)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

        self._apply_style()
        self.refresh_manager()

    def _apply_style(self):
        self.details.setStyleSheet(
            "QTextEdit { "
            f"{metadata_font_qss(self._metadata_font)} "
            "background-color: #151719; color: #dcdcdc; border: 1px solid #333333; "
            "}"
        )

    def _heading(self, text):
        cursor = self.details.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        if cursor.position() > 0:
            cursor.insertText("\n", self._value_format)
        cursor.insertText(f"--- {text} ---\n", self._key_format)
        self.details.setTextCursor(cursor)

    def _kv(self, key, value):
        cursor = self.details.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(f"{key}: ", self._key_format)
        cursor.insertText(f"{value}\n", self._value_format)
        self.details.setTextCursor(cursor)

    def refresh_manager(self):
        self.refresh_btn.setEnabled(False)
        self.status.setText("Refreshing Manager Details…")
        try:
            props = self.owner.provider.get_manager_properties()
        except Login1Error as exc:
            self.details.clear()
            message = "Access denied" if "access" in str(exc).lower() else str(exc)
            self._heading("MANAGER")
            self._kv("Status", message)
            self._source_section(acquired=None)
            self.status.setText(f"Manager Details could not be read: {message}")
            return
        except Exception as exc:
            self.details.clear()
            self._heading("MANAGER")
            self._kv("Status", f"Read error — {exc}")
            self._source_section(acquired=None)
            self.status.setText(f"Manager Details could not be read: {exc}")
            return
        finally:
            self.refresh_btn.setEnabled(True)

        self._properties = dict(props or {})
        self._acquired_at = datetime.now().astimezone()
        self._render()
        self.status.setText(f"{len(self._properties)} Manager properties")

    def _render(self):
        self.details.clear()
        for section, fields in MANAGER_PROPERTY_GROUPS:
            present = [(key, label, kind) for key, label, kind in fields if key in self._properties]
            if not present:
                continue
            self._heading(section)
            for key, label, kind in present:
                self._kv(label, _manager_value(self._properties.get(key), kind))

        extras = sorted(
            ((k, v) for k, v in self._properties.items() if k not in MANAGER_KNOWN_PROPERTIES),
            key=lambda item: item[0].lower(),
        )
        if extras:
            self._heading("ADDITIONAL REPORTED PROPERTIES")
            for key, value in extras:
                self._kv(key, _generic_value(value))

        self._source_section(acquired=self._acquired_at)
        cursor = self.details.textCursor(); cursor.movePosition(QTextCursor.MoveOperation.Start); self.details.setTextCursor(cursor)
        self.details.verticalScrollBar().setValue(self.details.verticalScrollBar().minimum())

    def _source_section(self, acquired):
        self._heading("SOURCE")
        self._kv("D-Bus Service", SERVICE)
        self._kv("Object Path", MANAGER_PATH)
        self._kv("Interface", MANAGER_IFACE)
        self._kv("Access", "Ordinary-user, read-only")
        self._kv("Acquired", acquired.strftime("%Y-%m-%d %H:%M:%S %Z") if acquired else "Unavailable")


def _sources_canvas(owner):
    """Family Sources canvas (same presentation as Interrupts/Scheduler)."""
    widget = QTextEdit()
    widget.setReadOnly(True)
    widget.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
    font = owner._metadata_font
    widget.setFont(font)
    widget.document().setDefaultFont(font)
    widget.setCurrentFont(font)
    widget.setStyleSheet(
        "QTextEdit { "
        f"{metadata_font_qss(font)} "
        "background-color: #151719; color: #dcdcdc; border: 1px solid #333333; "
        "}"
    )
    return widget


def _populate_sources(widget):
    """Show the existing login1 provenance with the family Sources format."""
    key = QTextCharFormat()
    key.setForeground(QColor("#9cdcfe"))
    key.setFontWeight(600)
    value = QTextCharFormat()
    value.setForeground(QColor("#dcdcdc"))

    groups = [
        ("Primary Source", [
            ("Source", "systemd-logind D-Bus interface"),
            ("Bus", "System D-Bus"),
            ("Service", SERVICE),
            ("Manager", MANAGER_PATH),
        ]),
        ("Inventories", [
            ("Sessions", SESSION_IFACE),
            ("Users", USER_IFACE),
            ("Seats", SEAT_IFACE),
        ]),
        ("Manager Details", [
            ("Interface", MANAGER_IFACE),
            ("Properties", "org.freedesktop.DBus.Properties.GetAll"),
        ]),
        ("Transport", [
            ("Implementation", "Direct libsystemd sd-bus calls"),
            ("Boundary", "No loginctl output parsing"),
        ]),
        ("Access / Boundaries", [
            ("Access", "Ordinary-user, read-only inspection"),
            ("Not used", "PolicyKit, pkexec, privileged helper"),
            ("Control calls", "No session termination, activation, locking, linger changes, "
                              "seat changes, shutdown/reboot changes, or other Manager control calls"),
        ]),
    ]
    widget.clear()
    cursor = widget.textCursor()
    cursor.movePosition(QTextCursor.MoveOperation.End)
    for heading, rows in groups:
        if cursor.position() > 0:
            cursor.insertText("\n", value)
        cursor.insertText(heading + "\n", key)
        for label, detail in rows:
            cursor.insertText(label + ": ", key)
            cursor.insertText(str(detail) + "\n", value)
    widget.setTextCursor(cursor)
    cursor.movePosition(QTextCursor.MoveOperation.Start)
    widget.setTextCursor(cursor)
    widget.verticalScrollBar().setValue(0)


class LoginInspectorOptionsDialog(QDialog):
    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.setWindowTitle("Options — Login Inspector")
        self.resize(920, 680)

        root = QVBoxLayout(self)
        tabs = QTabWidget()
        root.addWidget(tabs, 1)

        appearance = QWidget()
        layout = QVBoxLayout(appearance)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        heading = QLabel("Appearance")
        font = heading.font(); font.setBold(True); heading.setFont(font)
        layout.addWidget(heading)
        note = QLabel(
            "Choose how the inventory and Metadata Details panes are arranged. "
            "F3 shows or hides Metadata Details, Ctrl+L toggles Horizontal/Vertical, "
            "Ctrl+/ opens Options, and Shift+F5 refreshes the active inventory."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        row = QHBoxLayout()
        row.addWidget(QLabel("Metadata layout:"))
        self.orientation = QComboBox()
        self.orientation.addItems(["Horizontal", "Vertical"])
        self.orientation.setCurrentText("Vertical" if owner.details_orientation == "vertical" else "Horizontal")
        self.orientation.currentTextChanged.connect(
            lambda text: owner.set_details_orientation(text.lower(), persist=True)
        )
        row.addWidget(self.orientation)
        row.addStretch(1)
        layout.addLayout(row)
        layout.addStretch(1)
        tabs.addTab(appearance, "Appearance")

        sources = QWidget()
        sources_layout = QVBoxLayout(sources)
        sources_layout.setContentsMargins(12, 12, 12, 12)
        sources_layout.setSpacing(10)
        sh = QLabel("Data Sources")
        sf = sh.font(); sf.setBold(True); sf.setPointSize(max(sf.pointSize(), 11)); sh.setFont(sf)
        sources_layout.addWidget(sh)
        sn = QLabel("Direct read-only system D-Bus inspection of systemd-logind.")
        sn.setWordWrap(True)
        sources_layout.addWidget(sn)
        source_text = _sources_canvas(owner)
        _populate_sources(source_text)
        sources_layout.addWidget(source_text, 1)
        tabs.addTab(sources, "Sources")

        export_page = QWidget()
        export_layout = QVBoxLayout(export_page)
        export_layout.setContentsMargins(12, 12, 12, 12)
        export_layout.setSpacing(10)
        eh = QLabel("Export")
        ef = eh.font(); ef.setBold(True); eh.setFont(ef)
        export_layout.addWidget(eh)
        en = QLabel(
            "Export the currently visible rows of the active Sessions, Users, or Seats inventory. "
            "Export uses the completed snapshot already in memory and never refreshes or queries another inventory."
        )
        en.setWordWrap(True)
        export_layout.addWidget(en)
        export_layout.addStretch(1)
        erow = QHBoxLayout(); erow.addStretch(1)
        eb = QPushButton("Export...")
        eb.clicked.connect(owner.export_active_inventory)
        erow.addWidget(eb)
        export_layout.addLayout(erow)
        tabs.addTab(export_page, "Export")

        about = QWidget()
        al = QVBoxLayout(about)
        al.setContentsMargins(24, 20, 24, 18); al.setSpacing(8)
        icon = QLabel(); icon.setAlignment(Qt.AlignmentFlag.AlignCenter); icon.setFixedSize(112, 112)
        icon_path = Path(__file__).resolve().parent / "icon.png"
        if icon_path.is_file():
            pix = QPixmap(str(icon_path))
            if not pix.isNull():
                icon.setPixmap(pix.scaled(112, 112, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        al.addWidget(icon, alignment=Qt.AlignmentFlag.AlignHCenter)
        name = QLabel("<h2 style='margin:0'>Login Inspector</h2>"); name.setAlignment(Qt.AlignmentFlag.AlignCenter); al.addWidget(name)
        ver = QLabel(f"Version {APPLET_VERSION}"); ver.setAlignment(Qt.AlignmentFlag.AlignCenter); al.addWidget(ver)
        slogan = QLabel("<b>Expose. Explore. Explain.</b>"); slogan.setAlignment(Qt.AlignmentFlag.AlignCenter); al.addWidget(slogan)
        desc = QLabel("A read-only LinSpectacles applet for inspecting systemd-logind Sessions, Users, Seats, and Manager properties.")
        desc.setWordWrap(True); desc.setAlignment(Qt.AlignmentFlag.AlignCenter); al.addWidget(desc)
        details = QLabel(
            "<b>Build:</b> Standalone LinSpectacles applet<br>"
            f"<b>Organisation ID:</b> <a href='{APPLET_ORGANIZATION_URL}'>{APPLET_ORGANIZATION_ID}</a><br>"
            f"<b>Applet ID:</b> {APPLET_ID}"
        )
        details.setWordWrap(True)
        details.setOpenExternalLinks(True)
        details.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction | Qt.TextInteractionFlag.TextSelectableByMouse)
        details.setAlignment(Qt.AlignmentFlag.AlignCenter); al.addWidget(details)
        copyright_label = QLabel("Copyright © 2026 <a href='https://github.com/brunonlinespace'>brunonlinespace</a>")
        copyright_label.setOpenExternalLinks(True); copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter); al.addWidget(copyright_label)
        lic = QLabel("Licensed under GNU GPLv3 or later."); lic.setAlignment(Qt.AlignmentFlag.AlignCenter); al.addWidget(lic)
        readme_url = QUrl.fromLocalFile(str(Path(__file__).resolve().parent.parent / "README.md")).toString()
        license_url = QUrl.fromLocalFile(str(Path(__file__).resolve().parent.parent / "LICENSE")).toString()
        links = QLabel(
            f"<a href='{readme_url}'>README</a> &nbsp;·&nbsp; "
            f"<a href='{license_url}'>License</a> &nbsp;·&nbsp; "
            f"<a href='{APPLET_REPOSITORY}'>Repository</a>"
        )
        links.setOpenExternalLinks(True); links.setAlignment(Qt.AlignmentFlag.AlignCenter); al.addWidget(links)
        al.addStretch(1)
        tabs.addTab(about, "About")

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)


class LoginInspectorTab(QWidget):
    def __init__(self, parent=None, provider=None):
        super().__init__(parent)
        self.provider = provider or Login1Provider()
        self.settings = QSettings("brunonlinespace", "Login Inspector")
        self.snapshots: dict[str, list[dict[str, Any]] | None] = {k: None for k in INVENTORIES}
        self.acquired_at: dict[str, datetime | None] = {k: None for k in INVENTORIES}
        self.runtime = {
            k: {"search": "", "filter": "", "selected": None, "scroll": 0}
            for k in INVENTORIES
        }
        self.sort_state = {}
        for inv in INVENTORIES:
            default_col, default_reverse = DEFAULT_SORT[inv]
            col = str(self.settings.value(f"{inv}/sort_column", default_col) or default_col)
            reverse = str(self.settings.value(f"{inv}/sort_desc", "true" if default_reverse else "false")).lower() in {"1", "true", "yes"}
            if col not in {c[0] for c in COLUMNS[inv]}:
                col, reverse = default_col, default_reverse
            self.sort_state[inv] = [col, reverse]

        self.inventory = str(self.settings.value("inventory", "sessions") or "sessions")
        if self.inventory not in INVENTORIES:
            self.inventory = "sessions"
        self.details_orientation = str(self.settings.value("details_orientation", "horizontal") or "horizontal").lower()
        if self.details_orientation not in {"horizontal", "vertical"}:
            self.details_orientation = "horizontal"
        self._metadata_font = QFont("Monospace")
        self._text_bg = "#1e1e1e"; self._text_fg = "#dcdcdc"
        self._key_color = QColor("#4ec9b0"); self._value_color = QColor("#ce9178")
        self._heading_color = QColor("#dcdcdc")
        self._column_callback = None
        self._configuring = False
        self._visible_records: list[dict[str, Any]] = []
        self._table_inventory: str | None = None

        self._setup_ui()
        self._setup_shortcuts()
        self._restore_ui_state()
        self._activate_inventory(self.inventory, initial=True)

    # ---------- shell / host ----------
    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        top = QHBoxLayout()
        self.stats_label = QLabel("Sessions: 0")
        f = self.stats_label.font(); f.setBold(True); f.setPointSize(max(f.pointSize(), 11)); self.stats_label.setFont(f)
        top.addWidget(self.stats_label)
        top.addStretch(1)
        inventory_label = QLabel("Inventory:")
        inventory_label.setStyleSheet("font-weight: 600;")
        top.addWidget(inventory_label)
        self.inventory_combo = QComboBox()
        self.inventory_combo.setMinimumWidth(170)
        for inv, label in (("sessions", "Sessions"), ("users", "Users"), ("seats", "Seats")):
            self.inventory_combo.addItem(label, inv)
        self.inventory_combo.currentIndexChanged.connect(self._inventory_changed)
        top.addWidget(self.inventory_combo)
        self.manager_btn = QPushButton("Manager Details...")
        self.manager_btn.clicked.connect(self.show_manager_details)
        top.addWidget(self.manager_btn)
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self.refresh_active_inventory)
        top.addWidget(self.refresh_btn)
        self.options_btn = QPushButton("Options...")
        self.options_btn.clicked.connect(self.show_options)
        top.addWidget(self.options_btn)
        root.addLayout(top)

        filters = QHBoxLayout()
        sl = QLabel("Search:"); sl.setStyleSheet("font-weight: 600;"); filters.addWidget(sl)
        self.search_entry = QLineEdit(); self.search_entry.setPlaceholderText("Search items..."); self.search_entry.setMaximumWidth(280)
        self.search_entry.textChanged.connect(self._on_search_changed); filters.addWidget(self.search_entry)
        self.filter_label = QLabel("Class:"); self.filter_label.setStyleSheet("font-weight: 600;"); filters.addWidget(self.filter_label)
        self.filter_combo = QComboBox(); self.filter_combo.setMinimumWidth(190); self.filter_combo.currentTextChanged.connect(self._on_filter_changed); filters.addWidget(self.filter_combo)
        self.filter_status = QLabel(""); ff = self.filter_status.font(); ff.setItalic(True); self.filter_status.setFont(ff); filters.addWidget(self.filter_status)
        filters.addStretch(1)
        root.addLayout(filters)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(self.splitter, 1)

        self.table = QTableWidget()
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.itemSelectionChanged.connect(self._selection_changed)
        header = self.table.horizontalHeader()
        header.sectionClicked.connect(self._header_clicked)
        header.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        header.customContextMenuRequested.connect(self._column_menu)
        header.sectionResized.connect(self._column_resized)
        self.splitter.addWidget(self.table)

        self.details_panel = QWidget()
        dl = QVBoxLayout(self.details_panel); dl.setContentsMargins(8, 0, 0, 0)
        dh = QLabel("Metadata Details"); df = dh.font(); df.setBold(True); df.setPointSize(max(df.pointSize(), 11)); dh.setFont(df); dl.addWidget(dh)
        self.info_text = QTextEdit(); self.info_text.setReadOnly(True); self.info_text.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        self._metadata_font = apply_metadata_font(self.info_text)
        self.metadata_highlighter = MetadataHighlighter(self.info_text.document())
        dl.addWidget(self.info_text, 1)
        self.splitter.addWidget(self.details_panel)

        self.status_lbl = QLabel("Ready.")
        sf = self.status_lbl.font(); sf.setItalic(True); self.status_lbl.setFont(sf); self.status_lbl.setContentsMargins(4, 4, 4, 4)
        root.addWidget(self.status_lbl)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("F3"), self, activated=self.toggle_details)
        QShortcut(QKeySequence("Ctrl+L"), self, activated=self.toggle_orientation)
        QShortcut(QKeySequence("Ctrl+/"), self, activated=self.show_options)
        QShortcut(QKeySequence("Shift+F5"), self, activated=self.refresh_active_inventory)

    def _restore_ui_state(self):
        visible = str(self.settings.value("details_visible", "true")).lower() not in {"0", "false", "no"}
        self.details_panel.setVisible(visible)
        self.set_details_orientation(self.details_orientation, persist=False)
        raw = _setting_list(self.settings.value(f"splitter/{self.details_orientation}", []))
        if len(raw) == 2:
            try:
                self.splitter.setSizes([int(raw[0]), int(raw[1])])
            except ValueError:
                pass
        self.splitter.splitterMoved.connect(self._save_splitter)

    def apply_host_settings(self, settings=None, column_visibility_callback=None):
        settings = settings or {}
        self._metadata_font = apply_metadata_font(self.info_text, settings.get("metadata_font", ""))
        self._column_callback = column_visibility_callback if callable(column_visibility_callback) else None
        self._update_info_style()
        hidden = settings.get("hidden_columns")
        if hidden:
            # Host compatibility: apply only to the active inventory. Applet-owned per-inventory state remains authoritative afterwards.
            self._apply_hidden_ids(self.inventory, {str(x) for x in hidden}, persist=False)

    def set_theme_colors(self, text_bg, text_fg, key_fg, value_fg, status_bg, status_fg):
        self._text_bg = text_bg; self._text_fg = text_fg
        self._key_color = QColor(key_fg); self._value_color = QColor(value_fg); self._heading_color = QColor(text_fg)
        self._update_info_style()
        self.metadata_highlighter.set_colors(key_fg, value_fg, text_fg)
        self.status_lbl.setStyleSheet(f"QLabel {{ background: {status_bg}; color: {status_fg}; padding: 4px; }}")

    def _update_info_style(self):
        self.info_text.setStyleSheet(
            "QTextEdit { " f"background: {self._text_bg}; color: {self._text_fg}; border: 1px solid #666; " f"{metadata_font_qss(self._metadata_font)} }}"
        )

    # ---------- mode/state ----------
    def _inventory_changed(self, index):
        inventory = self.inventory_combo.itemData(index) if index >= 0 else None
        if inventory in INVENTORIES:
            self._activate_inventory(str(inventory))

    def _activate_inventory(self, inventory: str, initial=False):
        if inventory not in INVENTORIES:
            return
        if not initial and inventory == self.inventory and self.snapshots[inventory] is not None:
            return
        if not initial and self.inventory in INVENTORIES:
            self._save_runtime_state()
        self.inventory = inventory
        # The existing table may still contain records from the previous inventory.
        self._table_inventory = None
        self._visible_records = []
        self.settings.setValue("inventory", inventory)
        self.settings.sync()
        combo_index = self.inventory_combo.findData(inventory)
        if combo_index >= 0 and combo_index != self.inventory_combo.currentIndex():
            previous_signal_state = self.inventory_combo.blockSignals(True)
            try:
                self.inventory_combo.setCurrentIndex(combo_index)
            finally:
                self.inventory_combo.blockSignals(previous_signal_state)
        self._configure_columns()
        self._restore_runtime_widgets()
        if self.snapshots[inventory] is None:
            self._collect_active(initial=True)
        else:
            self._rebuild_filter_options()
            self._render()

    def _save_runtime_state(self):
        if self.inventory not in INVENTORIES:
            return
        state = self.runtime[self.inventory]
        state["search"] = self.search_entry.text()
        state["filter"] = self.filter_combo.currentText()
        state["selected"] = self._current_key()
        state["scroll"] = self.table.verticalScrollBar().value()

    def _restore_runtime_widgets(self):
        state = self.runtime[self.inventory]
        self.search_entry.blockSignals(True); self.search_entry.setText(state["search"]); self.search_entry.blockSignals(False)
        self._rebuild_filter_options()
        target = state["filter"]
        if target and self.filter_combo.findText(target) >= 0:
            self.filter_combo.setCurrentText(target)

    # ---------- columns ----------
    def _configure_columns(self):
        self._configuring = True
        previous_signal_state = self.table.blockSignals(True)
        try:
            defs = COLUMNS[self.inventory]
            self.table.clear()
            self.table.setRowCount(0)
            self.table.setColumnCount(len(defs))
            self.table.setHorizontalHeaderLabels([d[1] for d in defs])
            for i, (cid, _label, width, _align, default_visible) in enumerate(defs):
                stored = self.settings.value(f"{self.inventory}/width/{cid}")
                try:
                    width = int(stored) if stored is not None else width
                except (TypeError, ValueError):
                    pass
                self.table.setColumnWidth(i, max(35, width))
            hidden = self._hidden_ids(self.inventory)
            for i, (cid, _label, _w, _a, _visible) in enumerate(defs):
                self.table.setColumnHidden(i, cid in hidden)
            self._update_header_resize_modes()
        finally:
            self.table.blockSignals(previous_signal_state)
            self._configuring = False

    def _hidden_ids(self, inv: str) -> set[str]:
        key = f"{inv}/hidden_columns"
        if self.settings.contains(key):
            return set(_setting_list(self.settings.value(key)))
        return {cid for cid, _l, _w, _a, visible in COLUMNS[inv] if not visible}

    def _apply_hidden_ids(self, inv: str, hidden: set[str], *, persist=True):
        if inv != self.inventory:
            if persist:
                self.settings.setValue(f"{inv}/hidden_columns", "|".join(sorted(hidden)))
            return
        defs = COLUMNS[inv]
        known = {d[0] for d in defs}
        hidden = {x for x in hidden if x in known}
        if len(hidden) >= len(defs):
            hidden.discard(defs[0][0])
        self._configuring = True
        try:
            for i, d in enumerate(defs):
                self.table.setColumnHidden(i, d[0] in hidden)
            self._update_header_resize_modes()
        finally:
            self._configuring = False
        if persist:
            self.settings.setValue(f"{inv}/hidden_columns", "|".join(sorted(hidden)))
            self.settings.sync()
        if self._column_callback:
            self._column_callback(sorted(hidden))

    def _column_menu(self, pos):
        defs = COLUMNS[self.inventory]
        menu = QMenu(self.table)
        for i, (cid, label, *_rest) in enumerate(defs):
            action = menu.addAction(label)
            action.setCheckable(True)
            action.setChecked(not self.table.isColumnHidden(i))
            action.triggered.connect(lambda checked, idx=i: self._set_column_visible(idx, checked))
        menu.exec(self.table.horizontalHeader().mapToGlobal(pos))

    def _set_column_visible(self, index: int, visible: bool):
        if not (0 <= index < len(COLUMNS[self.inventory])):
            return
        visible_count = sum(not self.table.isColumnHidden(i) for i in range(self.table.columnCount()))
        if not visible and visible_count <= 1:
            self.set_status("At least one column must remain visible.")
            return
        hidden = self._hidden_ids(self.inventory)
        cid = COLUMNS[self.inventory][index][0]
        if visible: hidden.discard(cid)
        else: hidden.add(cid)
        self._apply_hidden_ids(self.inventory, hidden)

    def _column_resized(self, logical, _old, new):
        if self._configuring or not (0 <= logical < len(COLUMNS[self.inventory])):
            return
        cid = COLUMNS[self.inventory][logical][0]
        self.settings.setValue(f"{self.inventory}/width/{cid}", int(new))

    def _update_header_resize_modes(self):
        header = self.table.horizontalHeader()
        visible = [i for i in range(self.table.columnCount()) if not self.table.isColumnHidden(i)]
        if not visible:
            return
        last = visible[-1]
        for i in visible:
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch if i == last else QHeaderView.ResizeMode.Interactive)

    # ---------- acquisition ----------
    def refresh_active_inventory(self):
        self._save_runtime_state()
        self._collect_active(initial=False)

    def _collect_active(self, initial=False):
        inv = self.inventory
        singular = {"sessions": "sessions", "users": "users", "seats": "seats"}[inv]
        self.refresh_btn.setEnabled(False)
        self.set_status(f"Refreshing {singular}…")
        QApplication.processEvents()
        records = []
        raced_second = False
        try:
            for attempt in range(2):
                records, raced = self._collect_pass(inv)
                if not raced:
                    break
                if attempt == 1:
                    raced_second = True
            self.snapshots[inv] = records
            self.acquired_at[inv] = datetime.now().astimezone()
            self._rebuild_filter_options()
            self._render()
            total = len(records)
            noun = {"sessions": "session", "users": "user", "seats": "seat"}[inv]
            text = f"{total} {noun if total == 1 else noun + 's'}"
            if raced_second:
                text += " — inventory changed during refresh; showing latest successfully read state."
            self.set_status(text)
        except Login1Error as exc:
            self.snapshots[inv] = []
            self.acquired_at[inv] = None
            self._render()
            lower = f"{exc.name} {exc}".lower()
            if "serviceunknown" in lower or "namehasnoowner" in lower or "not provided" in lower:
                self.set_status("systemd-logind is unavailable. Inventory could not be obtained.")
            elif "accessdenied" in lower or "permission denied" in lower:
                self.set_status("Login Inspector inventory could not be read: Access denied")
            elif "no such file" in lower or "connection refused" in lower or "not connected" in lower:
                self.set_status("System D-Bus is unavailable.")
            else:
                self.set_status(f"Login Inspector inventory could not be read: {exc}")
        except Exception as exc:
            self.snapshots[inv] = []
            self.acquired_at[inv] = None
            self._render()
            self.set_status(f"Login Inspector inventory could not be read: {exc}")
        finally:
            self.refresh_btn.setEnabled(True)

    def _collect_pass(self, inv: str):
        listed = self.provider.list_objects(inv)
        records = []
        raced = False
        for obj in listed:
            try:
                props = self.provider.get_properties(inv, obj.object_path)
                records.append(self._record_from(inv, obj.key, obj.object_path, obj.seed, props, None))
            except Login1Error as exc:
                if exc.vanished:
                    raced = True
                    continue
                records.append(self._record_from(inv, obj.key, obj.object_path, obj.seed, {}, exc))
        return records, raced

    def _record_from(self, inv, key, object_path, seed, props, error):
        p = dict(props or {})
        if inv == "sessions":
            uid, user_obj = _pair(p.get("User"))
            seat, seat_obj = _pair(p.get("Seat"))
            rec = {
                "_key": str(p.get("Id", seed.get("Id", key))), "_object_path": object_path,
                "_raw_props": p, "_read_error": error, "_user_object": user_obj, "_seat_object": seat_obj,
                "session": str(p.get("Id", seed.get("Id", key))),
                "user": str(p.get("Name", seed.get("ListName", ""))),
                "uid": int(uid if uid not in {"", None} else seed.get("ListUID", 0)),
                "type": p.get("Type"), "class": p.get("Class"), "state": p.get("State"),
                "seat": seat if seat not in {None} else seed.get("ListSeat", ""),
                "tty": p.get("TTY"), "remote": p.get("Remote"), "timestamp": p.get("Timestamp"),
                "since": p.get("Timestamp"), "active": p.get("Active"), "vt": p.get("VTNr"),
                "display": p.get("Display"), "desktop": p.get("Desktop"), "service": p.get("Service"),
                "remote_host": p.get("RemoteHost"), "remote_user": p.get("RemoteUser"),
                "leader_pid": p.get("Leader"), "scope": p.get("Scope"), "audit_id": p.get("Audit"),
                "idle": p.get("IdleHint"), "locked": p.get("LockedHint"), "can_idle": p.get("CanIdle"),
                "can_lock": p.get("CanLock"),
            }
            return rec
        if inv == "users":
            display_id, display_obj = _pair(p.get("Display"))
            sessions = _pairs(p.get("Sessions"))
            uid = p.get("UID", seed.get("UID", int(key)))
            return {
                "_key": str(uid), "_object_path": object_path, "_raw_props": p, "_read_error": error,
                "_display_object": display_obj, "_sessions": sessions,
                "user": str(p.get("Name", seed.get("ListName", ""))), "uid": int(uid), "gid": p.get("GID"),
                "state": p.get("State"), "sessions_count": len(sessions), "display_session": display_id,
                "linger": p.get("Linger"), "idle": p.get("IdleHint"), "timestamp": p.get("Timestamp"),
                "since": p.get("Timestamp"), "runtime_path": p.get("RuntimePath"), "service": p.get("Service"),
                "slice": p.get("Slice"), "idle_since": p.get("IdleSinceHint"),
            }
        active_id, active_obj = _pair(p.get("ActiveSession"))
        sessions = _pairs(p.get("Sessions"))
        seat_id = str(p.get("Id", seed.get("Id", key)))
        return {
            "_key": seat_id, "_object_path": object_path, "_raw_props": p, "_read_error": error,
            "_active_object": active_obj, "_sessions": sessions,
            "seat": seat_id, "active_session": active_id, "sessions_count": len(sessions),
            "can_tty": p.get("CanTTY"), "can_graphical": p.get("CanGraphical"),
            "idle": p.get("IdleHint"), "idle_since": p.get("IdleSinceHint"),
        }

    # ---------- filtering/rendering ----------
    def _on_search_changed(self, text):
        self.runtime[self.inventory]["search"] = text
        self.runtime[self.inventory]["selected"] = self._current_key()
        self._render()

    def _on_filter_changed(self, text):
        if self._configuring:
            return
        self.runtime[self.inventory]["filter"] = text
        self.runtime[self.inventory]["selected"] = self._current_key()
        self._render()

    def _rebuild_filter_options(self):
        inv = self.inventory
        old = self.runtime[inv].get("filter", "")
        records = self.snapshots[inv] or []
        self._configuring = True
        try:
            self.filter_combo.clear()
            if inv == "sessions":
                self.filter_label.setText("Class:")
                values = sorted({str(r.get("class")) for r in records if r.get("class") not in {None, ""}}, key=str.lower)
                options = ["All Classes"] + values
            elif inv == "users":
                self.filter_label.setText("State:")
                values = sorted({str(r.get("state")) for r in records if r.get("state") not in {None, ""}}, key=str.lower)
                options = ["All States"] + values
            else:
                self.filter_label.setText("Capability:")
                options = ["All Seats", "TTY Capable", "Graphical Capable", "TTY + Graphical", "Neither"]
            self.filter_combo.addItems(options)
            if old and self.filter_combo.findText(old) >= 0:
                self.filter_combo.setCurrentText(old)
            else:
                self.filter_combo.setCurrentIndex(0)
                self.runtime[inv]["filter"] = options[0]
        finally:
            self._configuring = False

    def _matches_search(self, record, query):
        if not query:
            return True
        fields = {
            "sessions": ("session", "user", "uid", "type", "class", "state", "seat", "tty", "display", "desktop", "service", "remote_host", "remote_user", "scope", "leader_pid"),
            "users": ("user", "uid", "gid", "state", "runtime_path", "service", "slice", "display_session"),
            "seats": ("seat", "active_session"),
        }[self.inventory]
        values = [record.get(f, "") for f in fields]
        if self.inventory in {"users", "seats"}:
            values.extend(sid for sid, _path in record.get("_sessions", []))
        return any(query in str(v).lower() for v in values)

    def _matches_filter(self, record, selected):
        inv = self.inventory
        if inv == "sessions":
            return selected in {"", "All Classes"} or str(record.get("class", "")) == selected
        if inv == "users":
            return selected in {"", "All States"} or str(record.get("state", "")) == selected
        if selected in {"", "All Seats"}:
            return True
        tty = bool(record.get("can_tty")); graphical = bool(record.get("can_graphical"))
        return {
            "TTY Capable": tty,
            "Graphical Capable": graphical,
            "TTY + Graphical": tty and graphical,
            "Neither": not tty and not graphical,
        }.get(selected, True)

    def _sort_key(self, record, column):
        value = record.get(column)
        if value is None:
            return (1, "")
        if column in {"session", "seat"}:
            return (0, _natural_key(value))
        if column in {"uid", "gid", "sessions_count", "vt", "leader_pid", "audit_id", "timestamp", "since", "idle_since"}:
            try: return (0, int(value))
            except Exception: return (0, 0)
        if isinstance(value, bool):
            return (0, int(value))
        return (0, str(value).lower())

    def _render(self):
        inv = self.inventory
        records = list(self.snapshots[inv] or [])
        query = self.search_entry.text().strip().lower()
        selected_filter = self.filter_combo.currentText()
        matches = [r for r in records if self._matches_search(r, query) and self._matches_filter(r, selected_filter)]
        sort_col, reverse = self.sort_state[inv]
        matches.sort(key=lambda r: self._sort_key(r, sort_col), reverse=reverse)
        self._visible_records = matches

        wanted = self.runtime[inv].get("selected")
        current = self._current_key()
        if current is not None:
            wanted = current
        visible_keys = {r["_key"] for r in matches}
        if wanted not in visible_keys:
            wanted = matches[0]["_key"] if matches else None
        self.runtime[inv]["selected"] = wanted

        previous_signal_state = self.table.blockSignals(True)
        self._table_inventory = None
        try:
            self.table.setRowCount(len(matches))
            defs = COLUMNS[inv]
            for row, rec in enumerate(matches):
                for col, (cid, _label, _width, align, _default) in enumerate(defs):
                    display = self._display_cell(inv, cid, rec.get(cid))
                    item = SortItem(display, self._sort_key(rec, cid))
                    if col == 0:
                        item.setData(Qt.ItemDataRole.UserRole, rec)
                    item.setTextAlignment((Qt.AlignmentFlag.AlignRight if align == "right" else Qt.AlignmentFlag.AlignLeft) | Qt.AlignmentFlag.AlignVCenter)
                    self.table.setItem(row, col, item)
            target_row = -1
            if wanted is not None:
                for i, rec in enumerate(matches):
                    if rec["_key"] == wanted:
                        target_row = i; break
            if target_row >= 0:
                self.table.setCurrentCell(target_row, 0)
            else:
                self.table.clearSelection(); self.table.setCurrentCell(-1, -1)
            self._table_inventory = inv
        finally:
            self.table.blockSignals(previous_signal_state)

        total = len(records); shown = len(matches)
        label = {"sessions": "Sessions", "users": "Users", "seats": "Seats"}[inv]
        self.stats_label.setText(f"{label}: {total}")
        if query or selected_filter not in {"All Classes", "All States", "All Seats", ""}:
            self.filter_status.setText(f"(Showing {shown} of {total} records)")
        else:
            self.filter_status.clear()
        self._show_selected_metadata()
        try:
            self.table.verticalScrollBar().setValue(int(self.runtime[inv].get("scroll", 0)))
        except Exception:
            pass

    def _display_cell(self, inv, cid, value):
        if cid in {"remote", "active", "idle", "locked", "can_idle", "can_lock", "linger", "can_tty", "can_graphical"}:
            return _bool_text(value)
        if cid in {"since", "idle_since"}:
            return _compact_timestamp(value)
        if value is None:
            return "Unavailable"
        if isinstance(value, str) and value == "":
            return ""
        return str(value)

    def _header_clicked(self, section):
        defs = COLUMNS[self.inventory]
        if not (0 <= section < len(defs)):
            return
        cid = defs[section][0]
        current_col, reverse = self.sort_state[self.inventory]
        if current_col == cid:
            reverse = not reverse
        else:
            reverse = False
        self.sort_state[self.inventory] = [cid, reverse]
        self.settings.setValue(f"{self.inventory}/sort_column", cid)
        self.settings.setValue(f"{self.inventory}/sort_desc", bool(reverse))
        self.settings.sync()
        self.runtime[self.inventory]["selected"] = self._current_key()
        self._render()

    # ---------- metadata ----------
    def _current_record(self):
        if self._configuring or self._table_inventory != self.inventory:
            return None
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return item.data(Qt.ItemDataRole.UserRole) if item is not None else None

    def _current_key(self):
        rec = self._current_record()
        return rec.get("_key") if isinstance(rec, dict) else None

    def _selection_changed(self):
        if self._configuring or self._table_inventory != self.inventory:
            return
        key = self._current_key()
        self.runtime[self.inventory]["selected"] = key
        self._show_selected_metadata()

    def clear_info(self):
        self.info_text.clear()

    def append_info(self, text, style="value"):
        cursor = self.info_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(str(text))
        self.info_text.setTextCursor(cursor)

    def _heading(self, text):
        if self.info_text.toPlainText():
            self.append_info("\n")
        self.append_info(f"--- {text} ---\n")

    def _kv(self, key, value):
        self.append_info(f"{key}: ", "key")
        self.append_info(f"{value}\n", "value")

    def _show_selected_metadata(self):
        rec = self._current_record()
        self.clear_info()
        if not rec:
            return
        inv = self.inventory
        if inv == "sessions": self._session_metadata(rec)
        elif inv == "users": self._user_metadata(rec)
        else: self._seat_metadata(rec)
        self._additional_properties(rec)
        self._source_metadata(rec)
        cursor = self.info_text.textCursor(); cursor.movePosition(QTextCursor.MoveOperation.Start); self.info_text.setTextCursor(cursor)
        sb = self.info_text.verticalScrollBar(); sb.setValue(sb.minimum())

    def _session_metadata(self, r):
        p = r["_raw_props"]
        self._heading("SESSION")
        for k, v in (
            ("Session ID", _nonempty(p.get("Id", r.get("session")))), ("Type", _nonempty(p.get("Type"))),
            ("Class", _nonempty(p.get("Class"))), ("State", _nonempty(p.get("State"))),
            ("Active", _bool_text(p.get("Active"))), ("Created", _timestamp_text(p.get("Timestamp"))),
        ): self._kv(k, v)
        self._heading("IDENTITY")
        self._kv("User", _nonempty(p.get("Name", r.get("user"))))
        uid, _ = _pair(p.get("User")); self._kv("UID", uid if uid not in {"", None} else r.get("uid", "Unavailable"))
        self._heading("LOCATION")
        seat, _ = _pair(p.get("Seat")); self._kv("Seat", _nonempty(seat, none_text="None reported"))
        vt = p.get("VTNr"); self._kv("Virtual Terminal", "0 (no VT)" if vt == 0 else _nonempty(vt))
        self._kv("TTY", _nonempty(p.get("TTY"))); self._kv("Display", _nonempty(p.get("Display"))); self._kv("Desktop", _nonempty(p.get("Desktop")))
        self._heading("REMOTE")
        self._kv("Remote", _bool_text(p.get("Remote"))); self._kv("Remote Host", _nonempty(p.get("RemoteHost"))); self._kv("Remote User", _nonempty(p.get("RemoteUser")))
        self._heading("RUNTIME")
        self._kv("PAM Service", _nonempty(p.get("Service"))); self._kv("Session Scope", _nonempty(p.get("Scope")))
        self._kv("Leader PID", _nonempty(p.get("Leader"))); self._kv("Leader PIDFD ID", _nonempty(p.get("LeaderPIDFDId")))
        self._kv("Audit Session ID", _nonempty(p.get("Audit")))
        self._heading("ACTIVITY")
        self._kv("Idle Hint", _bool_text(p.get("IdleHint"))); self._kv("Idle Since", _timestamp_text(p.get("IdleSinceHint")))
        self._kv("Can Idle", _bool_text(p.get("CanIdle"))); self._kv("Can Lock", _bool_text(p.get("CanLock"))); self._kv("Locked Hint", _bool_text(p.get("LockedHint")))
        self._heading("DEVICE ACCESS")
        extra = p.get("ExtraDeviceAccess")
        if extra is None: self._kv("Extra Device Access", "Unavailable")
        elif isinstance(extra, list) and extra:
            self._kv("Extra Device Access", _generic_value(extra[0]))
            for item in extra[1:]: self._kv("", _generic_value(item))
        elif isinstance(extra, list): self._kv("Extra Device Access", "None reported")
        else: self._kv("Extra Device Access", _generic_value(extra))

    def _user_metadata(self, r):
        p = r["_raw_props"]
        self._heading("USER")
        self._kv("User", _nonempty(p.get("Name", r.get("user")))); self._kv("UID", _nonempty(p.get("UID", r.get("uid"))))
        self._kv("Primary GID", _nonempty(p.get("GID"))); self._kv("State", _nonempty(p.get("State"))); self._kv("Since", _timestamp_text(p.get("Timestamp")))
        self._heading("RUNTIME")
        self._kv("Runtime Path", _nonempty(p.get("RuntimePath"))); self._kv("User Service", _nonempty(p.get("Service")))
        self._kv("User Slice", _nonempty(p.get("Slice"))); self._kv("Linger", _bool_text(p.get("Linger")))
        self._heading("DISPLAY")
        display_id, display_path = _pair(p.get("Display")); self._kv("Display Session", _nonempty(display_id, none_text="None reported")); self._kv("Display Object", _nonempty(display_path, none_text="None reported"))
        self._heading("SESSIONS")
        sessions = _pairs(p.get("Sessions")); self._kv("Session Count", len(sessions))
        if sessions:
            for i, (sid, path) in enumerate(sessions):
                self._kv("Sessions" if i == 0 else "", f"{sid} — {path}")
        else: self._kv("Sessions", "None reported")
        self._heading("ACTIVITY")
        self._kv("Idle Hint", _bool_text(p.get("IdleHint"))); self._kv("Idle Since", _timestamp_text(p.get("IdleSinceHint")))

    def _seat_metadata(self, r):
        p = r["_raw_props"]
        self._heading("SEAT")
        self._kv("Seat ID", _nonempty(p.get("Id", r.get("seat"))))
        active_id, active_path = _pair(p.get("ActiveSession")); self._kv("Active Session", _nonempty(active_id, none_text="None reported")); self._kv("Active Session Object", _nonempty(active_path, none_text="None reported"))
        self._kv("Can TTY", _bool_text(p.get("CanTTY"))); self._kv("Can Graphical", _bool_text(p.get("CanGraphical")))
        self._heading("SESSIONS")
        sessions = _pairs(p.get("Sessions")); self._kv("Session Count", len(sessions))
        if sessions:
            for i, (sid, path) in enumerate(sessions): self._kv("Sessions" if i == 0 else "", f"{sid} — {path}")
        else: self._kv("Sessions", "None reported")
        self._heading("ACTIVITY")
        self._kv("Idle Hint", _bool_text(p.get("IdleHint"))); self._kv("Idle Since", _timestamp_text(p.get("IdleSinceHint")))

    def _additional_properties(self, r):
        p = r.get("_raw_props", {})
        extra = [(k, v) for k, v in p.items() if k not in KNOWN_PROPERTIES[self.inventory]]
        if extra:
            self._heading("ADDITIONAL REPORTED PROPERTIES")
            for key, value in sorted(extra, key=lambda kv: kv[0].lower()): self._kv(key, _generic_value(value))
        if r.get("_read_error") is not None:
            self._heading("PROPERTY READ")
            err = r["_read_error"]
            label = "Access denied" if "access" in str(err).lower() else f"Read error — {err}"
            self._kv("Status", label)

    def _source_metadata(self, r):
        self._heading("SOURCE")
        self._kv("D-Bus Service", SERVICE); self._kv("Manager Object", MANAGER_PATH)
        self._kv("Object Path", r.get("_object_path", "Unavailable"))
        self._kv("Interface", {"sessions": SESSION_IFACE, "users": USER_IFACE, "seats": SEAT_IFACE}[self.inventory])
        acquired = self.acquired_at.get(self.inventory)
        self._kv("Acquired", acquired.strftime("%Y-%m-%d %H:%M:%S %Z") if acquired else "Unavailable")

    # ---------- options/export/layout ----------
    def show_manager_details(self):
        ManagerDetailsDialog(self).exec()

    def show_options(self):
        LoginInspectorOptionsDialog(self).exec()

    def get_export_records(self):
        defs = COLUMNS[self.inventory]
        visible_ids = [cid for i, (cid, *_rest) in enumerate(defs) if not self.table.isColumnHidden(i)]
        output = []
        for rec in self._visible_records:
            item = {}
            for cid in visible_ids:
                value = rec.get(cid)
                if cid in {"since", "idle_since"}:
                    item[cid] = _compact_timestamp(value)
                else:
                    item[cid] = value if value is not None else "Unavailable"
            output.append(item)
        return output

    def export_active_inventory(self):
        records = self.get_export_records()
        if not records:
            QMessageBox.information(self, "Export", "There are no visible records to export.")
            return
        defs = COLUMNS[self.inventory]
        columns = [d[:4] for i, d in enumerate(defs) if not self.table.isColumnHidden(i)]
        acquired = self.acquired_at.get(self.inventory)
        interface = {"sessions": SESSION_IFACE, "users": USER_IFACE, "seats": SEAT_IFACE}[self.inventory]
        sections = {
            "Source": (
                f"Applet: {APPLET_NAME}\nVersion: {APPLET_VERSION}\n"
                f"Inventory: {self.inventory.title()}\n"
                f"Acquired: {acquired.strftime('%Y-%m-%d %H:%M:%S %Z') if acquired else 'Unavailable'}\n"
                f"Service: {SERVICE}\n"
                f"Interface: {interface}\n"
                f"Visible records: {len(records)}"
            )
        }
        title = f"{APPLET_NAME} — {self.inventory.title()}"
        path = export_records_dialog(self, title, records, columns=columns, sections=sections)
        if path is not None:
            self.set_status(f"Exported data to {path}")

    def toggle_details(self):
        visible = not self.details_panel.isVisible()
        self.details_panel.setVisible(visible)
        self.settings.setValue("details_visible", visible); self.settings.sync()

    def toggle_orientation(self):
        self.set_details_orientation("vertical" if self.details_orientation == "horizontal" else "horizontal")

    def set_details_orientation(self, orientation: str, persist=True):
        orientation = orientation if orientation in {"horizontal", "vertical"} else "horizontal"
        self.details_orientation = orientation
        dl = self.details_panel.layout()
        if orientation == "vertical":
            self.splitter.setOrientation(Qt.Orientation.Vertical); dl.setContentsMargins(0, 8, 0, 0)
            if not self.settings.contains("splitter/vertical"): self.splitter.setSizes([430, 330])
        else:
            self.splitter.setOrientation(Qt.Orientation.Horizontal); dl.setContentsMargins(8, 0, 0, 0)
            if not self.settings.contains("splitter/horizontal"): self.splitter.setSizes([480, 700])
        raw = _setting_list(self.settings.value(f"splitter/{orientation}", []))
        if len(raw) == 2:
            try: self.splitter.setSizes([int(raw[0]), int(raw[1])])
            except ValueError: pass
        if persist:
            self.settings.setValue("details_orientation", orientation); self.settings.sync()

    def _save_splitter(self, *_):
        sizes = self.splitter.sizes()
        if len(sizes) == 2:
            self.settings.setValue(f"splitter/{self.details_orientation}", f"{sizes[0]}|{sizes[1]}")

    def set_status(self, text):
        self.status_lbl.setText(str(text))


def create_applet(parent=None):
    return LoginInspectorTab(parent=parent)


def run_standalone():
    import sys
    from PyQt6.QtWidgets import QMainWindow

    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName(APPLET_NAME)
    app.setOrganizationName("brunonlinespace")
    app.setStyleSheet(STANDALONE_STYLESHEET)

    window = QMainWindow()
    window.setWindowTitle(f"{APPLET_NAME} {APPLET_VERSION} — LinSpectacles Applet")
    icon_path = Path(__file__).resolve().parent / "icon.png"
    if icon_path.is_file():
        from PyQt6.QtGui import QIcon
        window.setWindowIcon(QIcon(str(icon_path)))
    window.setCentralWidget(LoginInspectorTab())
    window.resize(1250, 780)
    window.show()
    return app.exec()
