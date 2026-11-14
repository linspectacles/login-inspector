#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal read-only sd-bus transport for org.freedesktop.login1.

This module intentionally uses libsystemd's sd-bus API directly rather than
parsing loginctl/busctl output. Only read-only List* and Properties.GetAll calls
are exposed.
"""

from __future__ import annotations

import ctypes
import ctypes.util
from dataclasses import dataclass
from typing import Any

SERVICE = b"org.freedesktop.login1"
MANAGER_PATH = b"/org/freedesktop/login1"
MANAGER_IFACE = b"org.freedesktop.login1.Manager"
PROPS_IFACE = b"org.freedesktop.DBus.Properties"


class Login1Error(RuntimeError):
    def __init__(self, message: str, *, name: str = "", code: int | None = None):
        super().__init__(message)
        self.name = name
        self.code = code

    @property
    def vanished(self) -> bool:
        marker = f"{self.name} {self}".lower()
        return any(token in marker for token in (
            "unknownobject", "nosuchobject", "unknown object",
            "no such object", "unknown session", "unknown user", "unknown seat",
        ))


class _SdBusError(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_char_p),
        ("message", ctypes.c_char_p),
        ("_need_free", ctypes.c_int),
    ]


@dataclass(frozen=True)
class ListedObject:
    key: str
    object_path: str
    seed: dict[str, Any]


def _decode_cstr(value: bytes | None) -> str:
    return value.decode("utf-8", "replace") if value else ""


class SdBus:
    """Small synchronous sd-bus reader."""

    def __init__(self):
        library = ctypes.util.find_library("systemd") or "libsystemd.so.0"
        try:
            self.lib = ctypes.CDLL(library)
        except OSError as exc:
            raise Login1Error(f"libsystemd is unavailable: {exc}") from exc
        self._configure()
        self.bus = ctypes.c_void_p()
        rc = self.lib.sd_bus_open_system(ctypes.byref(self.bus))
        if rc < 0:
            raise Login1Error(self._errno_text(rc), code=rc)

    def _configure(self):
        L = self.lib
        L.sd_bus_open_system.argtypes = [ctypes.POINTER(ctypes.c_void_p)]
        L.sd_bus_open_system.restype = ctypes.c_int
        L.sd_bus_unref.argtypes = [ctypes.c_void_p]
        L.sd_bus_unref.restype = ctypes.c_void_p
        L.sd_bus_message_unref.argtypes = [ctypes.c_void_p]
        L.sd_bus_message_unref.restype = ctypes.c_void_p
        L.sd_bus_error_free.argtypes = [ctypes.POINTER(_SdBusError)]
        L.sd_bus_error_free.restype = None
        L.sd_bus_message_peek_type.argtypes = [
            ctypes.c_void_p, ctypes.POINTER(ctypes.c_char), ctypes.POINTER(ctypes.c_char_p)
        ]
        L.sd_bus_message_peek_type.restype = ctypes.c_int
        L.sd_bus_message_enter_container.argtypes = [ctypes.c_void_p, ctypes.c_char, ctypes.c_char_p]
        L.sd_bus_message_enter_container.restype = ctypes.c_int
        L.sd_bus_message_exit_container.argtypes = [ctypes.c_void_p]
        L.sd_bus_message_exit_container.restype = ctypes.c_int
        L.sd_bus_message_read_basic.argtypes = [ctypes.c_void_p, ctypes.c_char, ctypes.c_void_p]
        L.sd_bus_message_read_basic.restype = ctypes.c_int
        # sd_bus_call_method is variadic. Declaring the fixed prefix keeps pointer
        # conversion correct while still allowing the method-specific varargs.
        L.sd_bus_call_method.argtypes = [
            ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
            ctypes.c_char_p, ctypes.POINTER(_SdBusError), ctypes.POINTER(ctypes.c_void_p),
            ctypes.c_char_p,
        ]
        L.sd_bus_call_method.restype = ctypes.c_int

    def close(self):
        if getattr(self, "bus", None):
            self.lib.sd_bus_unref(self.bus)
            self.bus = ctypes.c_void_p()

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self.close()

    def _errno_text(self, rc: int) -> str:
        code = abs(int(rc))
        try:
            import os
            return os.strerror(code)
        except Exception:
            return f"D-Bus error {rc}"

    def _call(self, path: bytes, interface: bytes, member: bytes, signature: bytes | None = None, *args):
        error = _SdBusError()
        reply = ctypes.c_void_p()
        if signature is None:
            rc = self.lib.sd_bus_call_method(
                self.bus, SERVICE, path, interface, member,
                ctypes.byref(error), ctypes.byref(reply), None,
            )
        else:
            rc = self.lib.sd_bus_call_method(
                self.bus, SERVICE, path, interface, member,
                ctypes.byref(error), ctypes.byref(reply), signature, *args,
            )
        if rc < 0:
            name = _decode_cstr(error.name)
            message = _decode_cstr(error.message) or self._errno_text(rc)
            self.lib.sd_bus_error_free(ctypes.byref(error))
            if reply:
                self.lib.sd_bus_message_unref(reply)
            raise Login1Error(message, name=name, code=rc)
        self.lib.sd_bus_error_free(ctypes.byref(error))
        return reply

    def call_manager_list(self, member: str) -> Any:
        reply = self._call(MANAGER_PATH, MANAGER_IFACE, member.encode("ascii"))
        try:
            return self._decode_message(reply)
        finally:
            self.lib.sd_bus_message_unref(reply)

    def get_all(self, object_path: str, interface: str) -> dict[str, Any]:
        iface_bytes = interface.encode("utf-8")
        reply = self._call(
            object_path.encode("utf-8"), PROPS_IFACE, b"GetAll", b"s",
            ctypes.c_char_p(iface_bytes),
        )
        try:
            value = self._decode_message(reply)
        finally:
            self.lib.sd_bus_message_unref(reply)
        if isinstance(value, list) and len(value) == 1 and isinstance(value[0], dict):
            return value[0]
        if isinstance(value, dict):
            return value
        raise Login1Error(f"Unexpected Properties.GetAll reply for {interface}: {type(value).__name__}")

    def _decode_message(self, message: ctypes.c_void_p) -> Any:
        values = []
        while True:
            present = self.lib.sd_bus_message_peek_type(message, None, None)
            if present < 0:
                raise Login1Error(self._errno_text(present), code=present)
            if present == 0:
                break
            values.append(self._decode_one(message))
        return values[0] if len(values) == 1 else values

    def _peek(self, message):
        type_c = ctypes.c_char()
        contents = ctypes.c_char_p()
        rc = self.lib.sd_bus_message_peek_type(message, ctypes.byref(type_c), ctypes.byref(contents))
        if rc < 0:
            raise Login1Error(self._errno_text(rc), code=rc)
        if rc == 0:
            return None, None
        return type_c.value.decode("ascii"), _decode_cstr(contents.value)

    def _decode_one(self, message):
        kind, contents = self._peek(message)
        if kind is None:
            raise Login1Error("Unexpected end of D-Bus message")

        if kind in {"a", "r", "e", "v", "(" , "{"}:
            container_kind = kind
            # sd-bus represents structs/dict entries with r/e when peeking.
            rc = self.lib.sd_bus_message_enter_container(
                message, container_kind.encode("ascii"),
                contents.encode("ascii") if contents else None,
            )
            if rc < 0:
                raise Login1Error(self._errno_text(rc), code=rc)
            children = []
            while True:
                present = self.lib.sd_bus_message_peek_type(message, None, None)
                if present < 0:
                    raise Login1Error(self._errno_text(present), code=present)
                if present == 0:
                    break
                children.append(self._decode_one(message))
            rc = self.lib.sd_bus_message_exit_container(message)
            if rc < 0:
                raise Login1Error(self._errno_text(rc), code=rc)

            if kind == "v":
                return children[0] if children else None
            if kind in {"r", "("}:
                return tuple(children)
            if kind in {"e", "{"}:
                return tuple(children)
            if kind == "a":
                if children and all(isinstance(x, tuple) and len(x) == 2 for x in children) and contents.startswith("{"):
                    return {str(k): v for k, v in children}
                return children

        if kind in {"s", "o", "g"}:
            value = ctypes.c_char_p()
            self._read_basic(message, kind, ctypes.byref(value))
            return _decode_cstr(value.value)
        if kind == "b":
            value = ctypes.c_int()
            self._read_basic(message, kind, ctypes.byref(value))
            return bool(value.value)
        if kind in {"u", "h"}:
            value = ctypes.c_uint32() if kind == "u" else ctypes.c_int()
            self._read_basic(message, kind, ctypes.byref(value))
            return int(value.value)
        if kind == "i":
            value = ctypes.c_int32()
            self._read_basic(message, kind, ctypes.byref(value))
            return int(value.value)
        if kind == "t":
            value = ctypes.c_uint64()
            self._read_basic(message, kind, ctypes.byref(value))
            return int(value.value)
        if kind == "x":
            value = ctypes.c_int64()
            self._read_basic(message, kind, ctypes.byref(value))
            return int(value.value)
        if kind == "q":
            value = ctypes.c_uint16()
            self._read_basic(message, kind, ctypes.byref(value))
            return int(value.value)
        if kind == "n":
            value = ctypes.c_int16()
            self._read_basic(message, kind, ctypes.byref(value))
            return int(value.value)
        if kind == "y":
            value = ctypes.c_ubyte()
            self._read_basic(message, kind, ctypes.byref(value))
            return int(value.value)
        if kind == "d":
            value = ctypes.c_double()
            self._read_basic(message, kind, ctypes.byref(value))
            return float(value.value)

        raise Login1Error(f"Unsupported D-Bus type {kind!r} ({contents})")

    def _read_basic(self, message, kind: str, out_ptr):
        rc = self.lib.sd_bus_message_read_basic(message, kind.encode("ascii"), out_ptr)
        if rc < 0:
            raise Login1Error(self._errno_text(rc), code=rc)
        if rc == 0:
            raise Login1Error(f"Missing D-Bus basic value of type {kind}")


class Login1Provider:
    SESSION_IFACE = "org.freedesktop.login1.Session"
    USER_IFACE = "org.freedesktop.login1.User"
    SEAT_IFACE = "org.freedesktop.login1.Seat"
    MANAGER_IFACE = "org.freedesktop.login1.Manager"

    def list_objects(self, inventory: str) -> list[ListedObject]:
        member = {"sessions": "ListSessions", "users": "ListUsers", "seats": "ListSeats"}[inventory]
        with SdBus() as bus:
            raw = bus.call_manager_list(member)
        rows = raw if isinstance(raw, list) else []
        output: list[ListedObject] = []
        for item in rows:
            if not isinstance(item, (tuple, list)):
                continue
            if inventory == "sessions" and len(item) >= 5:
                sid, uid, name, seat, path = item[:5]
                output.append(ListedObject(str(sid), str(path), {
                    "Id": str(sid), "ListUID": int(uid), "ListName": str(name), "ListSeat": str(seat)
                }))
            elif inventory == "users" and len(item) >= 3:
                uid, name, path = item[:3]
                output.append(ListedObject(str(int(uid)), str(path), {
                    "UID": int(uid), "ListName": str(name)
                }))
            elif inventory == "seats" and len(item) >= 2:
                seat, path = item[:2]
                output.append(ListedObject(str(seat), str(path), {"Id": str(seat)}))
        return output

    def get_properties(self, inventory: str, object_path: str) -> dict[str, Any]:
        iface = {"sessions": self.SESSION_IFACE, "users": self.USER_IFACE, "seats": self.SEAT_IFACE}[inventory]
        with SdBus() as bus:
            return bus.get_all(object_path, iface)

    def get_manager_properties(self) -> dict[str, Any]:
        """Return read-only properties for org.freedesktop.login1.Manager."""
        with SdBus() as bus:
            return bus.get_all(MANAGER_PATH.decode("ascii"), self.MANAGER_IFACE)
