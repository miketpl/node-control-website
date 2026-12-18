# Tier overview — Free, Pro, AI

Node Control is one codebase with three gates. Free is the one to start with. A new Free activation starts a 14-day trial when the computer can be recognised and has not had one: all Engineer tasks, all reports, your own AI provider, and no device cap. One trial per computer. After 14 days, the Free Edition is free for up to 25 devices. Pro is the working set for a real estate, and it is the product you can get today. Pro includes bring your own AI provider. It uses your own API key. There is no AI subscription and no markup. The providers are Auto-detect, Backend (DGX / on-prem), Anthropic, OpenAI, Google Gemini, xAI Grok, OpenAI-compatible endpoint, Ollama, and Disabled. See [AI on Professional](../settings/ai-llm.md).

The AI edition is separate. It runs nine specialist AI agents on infrastructure you host, so the AI stays inside your network. It is not yet available to buy. It has no price and no download on the site.

## Quick comparison

| Feature | Free | Pro | AI |
|---|:---:|:---:|:---:|
| Device library | No device cap for the first 14 days. Then 25 shown. Manual add refuses the 26th. Imports keep the first 25 | Unlimited | Unlimited |
| Licence check | Online, then a 7-day offline grace, then the app is blocked until it can check again. One computer per licence. In-app updates from 0.9.41 | Paid licence. One computer per licence. In-app updates from 0.9.41 | Not yet available to buy |
| FREE VERSION badge in the status bar | ✓ | — | — |
| Multi-vendor SSH (Cisco, PA, HP, Aruba, Juniper, Arista, Dell, Extreme) | ✓ | ✓ | ✓ |
| **Sidebar** | | | |
| Home, Engineer, Reports, File Transfer | ✓ | ✓ | ✓ |
| Monitor, Discover, IPAM, Meraki Configurator, Firewall Analyser | — | ✓ | ✓ |
| Update tab | — | — | ✓ |
| AI page | — | — | ✓ |
| **Library** | | | |
| Add devices manually | No cap for the first 14 days. Then until 25 | ✓ | ✓ |
| Library Updater (subnet scan, not Discover) | greyed | ✓ | ✓ |
| Workbook import | No cap for the first 14 days. Then first 25 | ✓ | ✓ |
| GitHub push and pull | No cap for the first 14 days. Then a pull keeps the first 25, sorted by IP | ✓ | ✓, and a fallback repository |
| **Engineer tasks** | | | |
| None | ✓ | ✓ | ✓ |
| [Serial console](../tasks/serial-console.md), beside SSH/HTTPS on the Engineer tab | ✓ | ✓ | ✓ |
| [Local network terminal](../tasks/local-terminal.md), on the Engineer tab, in the log header. Networking commands only. No shell | ✓ | ✓ | ✓ |
| L2 Topology Builder | ✓ | ✓ | ✓ |
| Config Backup | ✓ | ✓ | ✓ |
| Save Config | ✓ | ✓ | ✓ |
| Find Device | one switch to start from, including Meraki wireless clients | Site and cores, including Meraki wireless clients | Site and cores, including Meraki wireless clients |
| File Transfer task, Packet Capture | Included for the first 14 days. Then greyed | ✓, hidden in Safe Mode | ✓, hidden in Safe Mode |
| Every other task | Included for the first 14 days. Then greyed, tooltip Upgrade to Pro to unlock this feature | ✓ | ✓ |
| **Reports** | | | |
| Inventory | ✓ | ✓ | ✓ |
| Security Audit (PSIRT), Lifecycle and EoX, and the other reports | Included for the first 14 days | ✓ | ✓ |
| [Access Review](../reports/access-review.md) | Included for the first 14 days | ✓ | ✓ |
| [Lab Export](../tasks/lab-export.md) to Cisco CML 2.10 or EVE-NG Community 6.2 | Included for the first 14 days | ✓ | ✓ |
| Update tab and Vuln Plan | — | — | ✓. Vuln Plan is a button on the Update tab |
| **AI** | | | |
| Payload dialog | opens, nothing is sent | opt-in, your provider | opt-in, your provider |
| A provider you can configure for sending | Included for the first 14 days. Then you cannot configure a provider for sending | ✓ | ✓ |
| AI dashboard, chat, and backend assistant | — | — | ✓ |

## Free

Free is a working copy for a small estate.

A new activation starts a 14-day trial when the computer can be recognised and has not had one. One trial per computer. A computer that cannot be recognised, or that already had a trial, still gets Free. For those 14 days it includes all Engineer tasks, all reports, your own AI provider, and no device cap. The 14-day trial opens the full Pro app, including Monitor, Network Discovery, IPAM, Meraki Configurator, Firewall Analyser and Pathfinder. After the trial they return to example views until Pro. After 14 days the trial ends, and the limits below are what remains.

### What you get

- 25 devices in the library table. The status bar shows **FREE VERSION**
- Sidebar: Home, Engineer, Reports, File Transfer
- Tasks that run: None, L2 Topology Builder, Config Backup, Save Config, Find Device. Find Device is one switch at a time, single thread, with no site or cores model
- The Inventory report
- Workbook import, cut to the first 25. GitHub push and pull, with your own repository and token. A pull keeps the first 25, sorted by IP. Library Updater is greyed out
- An AI payload dialog that opens and sends nothing. You cannot configure a provider for sending. The Settings → AI / LLM tab is not shown
- The Free code is checked online. Offline, you have 7 days. After that the app is blocked until the check succeeds

### What is on Pro instead

The 14-day trial covers a subset of this list. It is described under Free. After 14 days, this list stays on Professional.

- A library past 25 devices, and a table that shows all of them
- Every task that Free greys out, with the tooltip **Upgrade to Pro to unlock this feature**. That includes L3 Topology Builder, Watcher of The WAN, Verify Device Types, Config Push, Config from File, Discover Variables, and config compliance
- Discover, Monitor, IPAM, the Meraki Configurator, and the Firewall Analyser. The Update tab is the AI edition, not Pro
- Reports other than Inventory
- Find Device across a site or a fabric. Meraki wireless clients are in Find Device on Free as well
- Feature-level AI on a provider you configure

A larger library left by Pro is not deleted when you install Free. The Free table shows 25 of those devices.

### How to get it

1. Visit [nodecontrol.io](https://nodecontrol.io)
2. Enter your email and platform
3. The page shows your `NC-XXXX-XXXX` activation code and starts the download. Confirm the email when you can
4. Install the Free build for your platform
5. Enter your code on first launch

## Pro

Pro is the tier for an engineer who needs the whole estate: maps, reports, compliance, and pushes.

### What you get beyond Free

- Unlimited devices, shown in full
- L3 Topology Builder, Watcher of The WAN, Discover, and Verify Device Types. L2 Topology Builder is already on Free
- The full report list, including Security Audit (the PSIRT checks), Lifecycle and EoX, and Change Summary. Pro has no Update tab and no Vuln Plan
- Find Device across a site or a fabric. Meraki wireless clients are in Find Device on Free as well
- Monitor, including live link status on L2 maps for Cisco IOS, IOS-XE, and NX-OS ports. Also IPAM, the Meraki Configurator, and the Firewall Analyser
- [Lab Export](../tasks/lab-export.md) to Cisco CML 2.10 or EVE-NG Community 6.2. Nothing connects to a device, so it is also available in Safe Mode
- [Access Review](../reports/access-review.md). Admin accounts on Palo Alto and FortiGate, with Cisco ASA as a preview
- Config Push. Full support is Cisco IOS, IOS-XE, and NX-OS. On Juniper Junos, revert restores the snapshot taken before the push; if that snapshot could not be taken, the revert is marked as manual. Every other vendor, Palo Alto included, gets a template only, with no reliable revert. Also the File Transfer task, Packet Capture, Config from File, and config compliance. After VLAN Port Finder, **Open port list** sends the ports you tick to the Config Compliance Audit, which then checks only those interfaces
- [Custom scripts](../settings/scripts.md) under Settings → Scripts
- Bring your own AI provider. Settings → AI / LLM uses your own API key. No Node Control AI subscription and no markup. The providers are Auto-detect, Backend (DGX / on-prem), Anthropic, OpenAI, Google Gemini, xAI Grok, OpenAI-compatible endpoint, Ollama, and Disabled. **Anonymise identifiable data before sending to AI** is on by default. **Enable AI analysis by default across all features** is off on a fresh install, so the Findings review does not run until you turn it on. From 0.9.41, Monitor on Pro and the AI edition has **Ask AI**, **Ask Network AI**, and **Architect Review**. **AI review** (Assess row, ticked by default) and **AI advisory** show on Pro and the AI edition. After the trial the Firewall Analyser returns to an example view until Pro. See [AI features overview](../settings/ai-features.md)
- GitHub push and pull without the 25-device cut. You still set your own repository and token

### How to get it

Buy from [nodecontrol.io](https://nodecontrol.io), or email [support@nodecontrol.io](mailto:support@nodecontrol.io).

Pro is one computer per licence. **Licence in use** offers **Move licence here**, confirmed with an emailed code. **Settings → General → Deactivate this computer** frees the licence. See [Your licence](../getting-started/licence.md).

## AI edition

The AI edition is not Professional with a switch turned on. It is nine specialist AI agents running on infrastructure you host. An on-prem GPU server is one example. The AI runs entirely inside your network.

It is a working product. It is not yet available to buy. There is no price and no download on the site.

These parts stay on this edition, not on Pro:

- **AI Chat** and the **AI Dashboard**
- the backend assistant
- the Update tab
- **Vuln Plan**, a button on the Update tab, next to **Check PSIRT**. It works from that tab's PSIRT results

The desktop talks to that backend over HTTP. Feature-level summaries on Pro do not use it. They use the provider in Settings → AI / LLM. Pro has no Update tab and no Vuln Plan.

### How to get it

Not yet available to buy. To register interest, email [support@nodecontrol.io](mailto:support@nodecontrol.io).

## Upgrading

- **Free → Pro**: see [Upgrading to Pro](upgrading.md)
- **Pro → AI**: the AI edition is not yet available to buy. Register interest at [support@nodecontrol.io](mailto:support@nodecontrol.io)

The library and the credentials carry forward. You do not re-enter devices.

## Both editions on one machine

Pro and Free install side by side. They are separate apps, with separate Gatekeeper and signature records. They share the data directory, so the library is the same file. That is useful when you want to see what Free will show before you hand a laptop to someone on Free.

## Which one

| You are | Pick |
|---|---|
| An engineer with up to 25 devices who wants an L2 map, Find Device, config backup, and an inventory | Free |
| Managing more than 25 devices, or you need L3/WAN maps, Discover, compliance, or pushes | Pro |
| You want nine specialist agents on infrastructure you host | AI edition, when it is on sale. It is not available to buy yet |
| Trying the tool before you buy | Free, then upgrade |
