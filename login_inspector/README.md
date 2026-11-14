# Login Inspector 0.0.11

Read-only LinSpectacles applet for the current `systemd-logind` object model.

## 0.0.11 Metadata Details host-font rendering correction

- Replaces Login Inspector's applet-specific Metadata Details insertion path with the Kernel Modules 0.0.5-authoritative `clear_info()` and `append_info()` cursor-insertion pattern.
- Sessions, Users and Seats retain their existing metadata fields, headings, source descriptions, highlighter, and host-applied metadata font settings.
- No changes to systemd-logind acquisition, inventory/filtering/selection, Manager Details, Sources, other Options, styling, exports, shortcuts, or logo.

## 0.0.10 Inventory label weight correction

- Changed only the `Inventory:` label from Qt `font.setBold(True)` to the existing Search/Class label stylesheet declaration `font-weight: 600;`.
- No layout, inventory, metadata, styling elsewhere, or inspection behaviour changes.

## 0.0.9 Manager Details / inventory selector correction

- Manager Details now uses the existing Options → Sources visual scheme: `#151719` canvas, `#333333` border, `#9cdcfe` headings/labels and `#dcdcdc` values; the Manager property acquisition and content are unchanged.
- Replaces the Sessions / Users / Seats radio-button row with a top-row **Inventory:** dropdown immediately before **Manager Details...**.
- Preserves the existing independent inventory snapshots, per-inventory search/filter/sort/selection, persisted inventory choice and shared Manager Details action.
- No changes to systemd-logind acquisition, other Options tabs, Metadata Details, exports, shortcut bindings or the official icon.

## 0.0.8 alternating-row stylesheet correction

- Matches Kernel Modules 0.0.5 exactly for the `QTableWidget` stylesheet property `alternate-background-color: #252526;`.
- Existing `setAlternatingRowColors(True)` is retained; no other stylesheet or behavioural changes.

## 0.0.7 inventory selection crash correction

- Prevents transient selection callbacks from reading records belonging to a previous inventory while Sessions, Users and Seats are reconfigured.
- Clears outdated rows during inventory changes and only reads selection metadata from the active, fully populated inventory.
- Safely resolves the Session ID fallback when a record does not contain a `session` key.
- Retains the 0.0.6 titlebar format, 0.0.5 Sources presentation, official icon and unchanged systemd-logind inspection backend.

## 0.0.6 titlebar format correction

- Standalone titlebar now follows the mandatory `Login Inspector 0.0.6 — LinSpectacles Applet` format (em dash).
- No inspection, UI-layout, Sources, metadata, branding-asset, or behavioural changes.

## 0.0.5 Options → Sources presentation convergence

- Aligns **Options → Sources** with the established LinSpectacles structured Sources canvas used by the current Interrupts, Scheduler, and other reference inspectors: dark `#151719` canvas, `#333333` border, blue `#9cdcfe` section/field labels and neutral `#dcdcdc` values.
- Replaces the former inline HTML/teal-orange Sources presentation with read-only formatted text while preserving all existing systemd-logind D-Bus provenance, inventory interfaces, Manager property acquisition, transport description and read-only safety boundaries.
- Does not change the main UI, inspection collector, inventory/selection/filtering, export, other Options tabs or icon.

## 0.0.4 official family logo correction

- Replaces the outdated penguin/X-ray `icon.png` with the official LinSpectacles green-goggles penguin/X-ray logo used by the Cgroups, Interrupts, D-Bus, Scheduler and other current inspector applets.
- Corrects the About-dialog and window icons through the existing `icon.png` references; no UI wiring or collector changes.
- Advances package/version metadata to 0.0.4 without reusing the previously issued 0.0.3 identifier.

## 0.0.3 identity migration

- Aligns this applet with the **LinSpectacles** identity, following the IPC Inspector family convention.
- Applet ID: `linspectacles-login-inspector`.
- Extracted/source package folder: `linspectacles_login_inspector`.
- Repository: `https://github.com/linspectacles/login-inspector`.
- Technical organisation ID: `linspectacles` (visible brand: `LinSpectacles`).
- Author, editor and publisher: `brunonlinespace`.
- Retains the 0.0.2 `create_applet()` package export and all existing inspection behaviour.

## Inventories

- **Sessions** — current `org.freedesktop.login1.Session` objects
- **Users** — users currently reported by `org.freedesktop.login1.User`
- **Seats** — current `org.freedesktop.login1.Seat` objects

`Manager Details...` provides a separate read-only snapshot of properties reported by `org.freedesktop.login1.Manager`. It is **not** a fourth inventory.

The collector talks directly to the **system D-Bus** through `libsystemd`'s `sd-bus` API. It does not parse `loginctl`, `who`, `w`, `last`, journal output, `/proc`, utmp/wtmp, or NSS account data.

## Safety

Inspection only. Manager Details uses `org.freedesktop.DBus.Properties.GetAll` and does not expose Manager control methods. There are no terminate, kill, activate, lock/unlock, linger, seat-attachment, shutdown/reboot, PolicyKit, `pkexec`, or root actions.

## Shortcuts

- `F3` — show/hide Metadata Details
- `Ctrl+L` — toggle Horizontal/Vertical layout
- `Ctrl+/` — Options
- `Shift+F5` — refresh the active inventory

## Requirements

- Linux with `systemd-logind`
- `libsystemd.so.0`
- PyQt6 for the GUI

Licensed under GPL-3.0-or-later.
