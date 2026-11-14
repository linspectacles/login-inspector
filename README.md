# Login Inspector

**Expose. Explore. Explain.**

Login Inspector is a read-only graphical inspector for the current `systemd-logind` object model: Sessions, Users, Seats and a separate Manager-properties snapshot.

Current release: **0.0.12**

Repository: <https://github.com/linspectacles/login-inspector>


<p align="center">
  <a href="https://github.com/brunonlinespace/brunonlinespace/blob/main/linspectacles/login-inspector.png">
    <img
      src="https://raw.githubusercontent.com/brunonlinespace/brunonlinespace/main/linspectacles/login-inspector.png"
      alt="Login Inspector screenshot"
      width="900"
    >
  </a>
</p>
## What Login Inspector is

Login Inspector talks directly to the **system D-Bus** through `libsystemd` sd-bus and reflects what `systemd-logind` currently reports. It does not reconstruct login state by mixing command output, journal records, utmp/wtmp or process scanning.

Login Inspector is inspired in part by **Microsoft Sysinternals LogonSessions and PsLoggedOn**, which make active login state easier to inspect. The LinSpectacles implementation reflects the current `systemd-logind` object model directly rather than translating Windows session concepts onto Linux.

The three inventories correspond directly to `org.freedesktop.login1.Session`, `.User` and `.Seat` objects. **Manager Details…** is a separate property snapshot, not a fourth inventory.

## Highlights

- **Sessions** inventory with user, UID, type, class, state, seat, TTY, remote/local and timing context.
- **Users** inventory with current logind state, sessions, display session, linger, runtime path and slice/service context where reported.
- **Seats** inventory with active session, session count, TTY/graphical capability and idle state.
- Separate **Manager Details…** read-only snapshot from `org.freedesktop.login1.Manager`.
- Direct sd-bus collection rather than parsing `loginctl`.
- No dependence on `who`, `w`, `last`, journal output, `/proc`, utmp/wtmp or NSS account enumeration for the inventory.
- Search, inventory-specific filters, configurable columns and Metadata Details.
- Persistent view/filter/column/sort/splitter presentation state.
- Options with Appearance, Sources, Export and About.
- No terminate, kill, lock/unlock, linger or seat-management actions.

## Inventories

### Sessions

Shows currently reported logind sessions. Additional optional columns expose activity, virtual terminal, display/desktop, service, remote peer, leader PID, scope, audit ID, idle and lock/capability state when logind reports those properties.

### Users

Shows the logind user objects currently known to the manager, including session count, display session, linger and runtime/slice context where available.

### Seats

Shows seat objects, active session, number of sessions and graphical/TTY capability where exposed.

## Manager Details

**Manager Details…** uses `org.freedesktop.DBus.Properties.GetAll` against `org.freedesktop.login1.Manager` to show a separate point-in-time snapshot of manager properties. Control methods are not exposed.

## Data source and transport

The collector uses the system D-Bus via `libsystemd.so.0` and the `org.freedesktop.login1` interfaces directly. The applet intentionally does not parse command-line presentation tools as its source of truth.

## Read-only guarantees

There are no terminate, kill, activate, lock/unlock, linger, seat-attachment, shutdown/reboot, PolicyKit, `pkexec` or root actions.

## Interface and export

The inventory selector, Search/filter row, table and Metadata Details follow the LinSpectacles inspector pattern. Refresh updates the active inventory; Options provides Appearance, Sources, Export and About.

## Useful keyboard shortcuts

| Command | Shortcut |
| --- | --- |
| Show / hide Metadata Details | `F3` |
| Toggle Horizontal / Vertical details layout | `Ctrl+L` |
| Refresh active inventory / snapshot | `Shift+F5` |
| Options | `Ctrl+/` |

The in-application interface remains authoritative for context-specific actions that do not have a global shortcut.

## Running from source

The current source is directly runnable on Linux. Runtime requirements are deliberately kept separate from distribution packaging:

- Python 3.
- PyQt6 for the graphical interface.
- Linux with `systemd-logind`.
- `libsystemd.so.0`, used directly for sd-bus access.

A local virtual environment is a straightforward way to run the applet without installing its Python GUI dependency into the system Python environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install PyQt6
python3 linspectacles_login_inspector/standalone.py
```

If PyQt6 is already provided by the Python environment you intend to use, the virtual-environment step is optional.

The standalone launcher is the canonical direct source entrypoint in this source package.

## LinSpectacles Hub

This applet can run independently, but it can also be installed and used inside **[LinSpectacles Hub](https://github.com/linspectacles/linspectacles-hub)**.

LinSpectacles Hub is the optional workbench for the LinSpectacles applet family. It provides shared applet discovery, navigation and management while each inspector remains independently runnable.

To install a portable or user applet through the Hub, open **Configuration... → Applets** and add the applet ZIP. Once discovered, the applet can be enabled and opened from the Hub navigation.

System-installed applets are discovered by the Hub from its system applet store and remain managed by the system package manager.

## Source layout and LinSpectacles integration

The applet source is contained in:

```text
linspectacles_login_inspector/
├── __init__.py
├── standalone.py
├── LICENSE
├── applet.json
├── README.md
└── login_inspector/
    ├── applet.py
    ├── _support.py
    ├── login1.py
    ├── icon.png
    └── README.md
```

`applet.json` provides the LinSpectacles applet identity and entrypoint metadata, while `create_applet()` in `applet.py` provides the host-loadable widget factory. `standalone.py` launches the same applet as an independent window.

## Configuration

UI preferences are stored through Qt `QSettings` under the `brunonlinespace` organisation and the applet’s application name. The exact persisted presentation fields depend on the applet, but are limited to UI/inspection presentation state such as view/filter choices, columns, sorting, splitter/layout state and Metadata Details where implemented.

The applet does not use configuration persistence as a path to modify the inspected Linux subsystem.

## Scope

Login Inspector owns the logind object model. Account databases, authentication policy, historical login logs and general process inspection are intentionally separate concerns.

## License

GNU General Public License v3.0 or later. See [`LICENSE`](LICENSE).

## Links

- LinSpectacles organisation: <https://github.com/linspectacles/>
- LinSpectacles Hub: <https://github.com/linspectacles/linspectacles-hub>
- Repository: <https://github.com/linspectacles/login-inspector>
- Issues: <https://github.com/linspectacles/login-inspector/issues>

<p align="center">
  <a href="https://github.com/linspectacles/login-inspector">
    <img
      src="login_inspector/icon.png"
      alt="Login Inspector"
      width="256"
    >
  </a>
</p>
