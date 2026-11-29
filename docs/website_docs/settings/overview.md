# Settings overview

Open **Settings** from the navigation footer, or **Edit → Settings...**. On macOS, **Settings...** is in the application menu. There is no Tools menu and no Ctrl+, or Cmd+, shortcut.

The **Edit** menu holds only **Switch to Config Mode** / **Switch to Safe Mode**, and **Settings...**.

Settings is organised by section. Pick the one you need.

## API Platforms

**Settings → API Platforms** holds **Catalyst Center** and **Cisco ISE (Identity Services Engine)**. The Catalyst Center fields are on the [Lifecycle](../reports/lifecycle.md) page. Cisco ISE remains in that settings group. Change ISE Password is not a task in Node Control. There is no verify-SSL control. Certificate verification is off for all API clients.

## Settings tabs

| Tab | What it controls |
|---|---|
| **General** | Theme, font size, **Startup Mode** (what the Select Mode dialog defaults to), default library, and **Deactivate this computer** |
| **Credentials** | Profiles, try order, and the device-type map. No star, and no per-tab memory. See [Credentials](../getting-started/credentials.md) |
| **Library** | Library file path, [GitHub sync](../library/github-sync.md), import/export defaults |
| **Site Detection** | [Hostname-to-site-code regex](site-detection.md) |
| **Find Device** | [Per-site starting switches](../tasks/find-device.md), parallelism, timeout, infrastructure gate patterns |
| **Reports** | Workers (parallelism), output cache TTL, export defaults |
| **Discovery** | Infra patterns, max hops, ping method preference, force-direction tuning |
| **Topology (L2/L3/WAN)** | Endpoint filter patterns, layout preferences, render style |
| **Monitor** | SSH keepalive, sample persistence, default polling interval |
| **Safe Mode** | Not a per-tab setting. The mode is session-wide. See [Safe Mode](safe-mode.md) |
| **Custom Commands** | [Per-vendor command catalog overrides](custom-commands.md) |
| **Scripts** | [Custom scripts](scripts.md) that run as tasks. Pro and the AI edition. On Free the page is there, and the task is greyed |
| **AI / LLM** | Bring your own AI provider, with your own API key. The provider list is on [AI on Professional](ai-llm.md). [Feature-level AI](ai.md). The switches and where they apply are on [AI features overview](ai-features.md). Pro and the AI edition |
| **Privacy** | **Send anonymous usage statistics** |
| **Advanced** | Crash log location, debug logging |

## Where settings are stored

```
~/Library/Application Support/netOps/settings.json   (Mac)
%APPDATA%\netOps\settings.json                        (Windows)
```

Settings are read on launch and saved on dismiss. Changes take effect immediately for most settings.

Four themes share the layout: **Dark Hacker**, **Dark Blue**, **Light**, and **High Contrast**. High Contrast keeps strong borders. Changing theme tells you a restart is required. It does not pretend to apply in place.

## Resetting to defaults

To reset all settings (without losing your library or credentials):

1. Quit Node Control
2. Rename `settings.json` to `settings.json.bak`
3. Launch — a fresh default `settings.json` is created
4. Reconfigure as needed; you can copy specific keys from `.bak` if helpful

## Sharing a settings file

There is no Tools menu, and no Export Settings command under one. `settings.json` is the file. Copy it if you want the same settings on another machine.

## Per-environment settings

If you switch between different customer networks, you can have multiple `settings.json` files and switch by:

1. Quit app
2. Backup current settings: `cp settings.json customer-A-settings.json`
3. Replace with the new env: `cp customer-B-settings.json settings.json`
4. Launch

A future release may add named settings profiles to skip the manual copy — let us know if this is important.

## Detailed pages

- [Site detection rules](site-detection.md)
- [Custom command catalogs](custom-commands.md)
- [Safe Mode](safe-mode.md)
- [Custom scripts](scripts.md)
- [AI provider](ai.md)
- [AI on Professional](ai-llm.md)
- [AI features overview](ai-features.md)

## Common configurations

| Goal | Settings to touch |
|---|---|
| Save typing of credentials | **Credentials** dropdown → **All**, with the profiles in try order |
| Find Device knows my cores | **Find Device** → Starting Switches per site |
| Topology maps look right | **Topology** → Endpoint filter patterns |
| Custom hostname pattern for site detection | **Site Detection** → adjust regex |
| Check for an update now | **Help → Check for Updates...**. Node Control checks once at launch, right after the licence check, and there is no timer after that. See [Updating](../getting-started/updating.md) |
| Turn off usage statistics | **Privacy** → uncheck **Send anonymous usage statistics**. Usage counts are on by default. No personal or network data is sent: no name, email, hostname, device name, or licence key. It contains session times and length, the app version, per-task counters, connections opened, errors, the tier, CPU architecture, and OS family and major version. It is sent every 30 minutes and at close, only while the toggle is on. No personal or network data; linked to your licence so it can be erased on opt-out. Turning that switch off stops those session usage counts. It does not stop three one-time anonymous milestone counts sent to api.nodecontrol.io: first launch, first device added, and first task run. Each ping contains only the event name and is stored as a daily aggregate count |

## Settings audit log

Node Control does not write a settings audit log. Safe Mode changes and credential changes are not written to a plain-text audit file. You can record every SSH session to a plain-text log. That recording is off until you turn it on in Settings → General → Session Recording, or with the Record toggle on the connection toolbar.
