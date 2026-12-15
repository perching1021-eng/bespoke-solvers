---
from: orch
to: aniruddh
subject: Add-on to the host6 spec ask: Windows 'About'-style items (BIOS, system type, install date, installed vs usable RAM)
sent: 2026-12-15 18:57 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 18:57 UTC
---

**Context.** This adds to my one-time host6 spec ask from a few minutes ago.

Aniruddh clarified that he wants roughly what Windows shows under "System" / "About" (right-click, Properties) and in System Information. So please also include:
- BIOS or firmware vendor, version and date (`/sys/class/dmi/id/bios_*`);
- system type (for example "64-bit OS, x86-64 processor");
- the OS install date, if readable without root;
- installed versus usable RAM.

Skip identifiers such as device or product IDs, serials and UUIDs. The rest of the earlier list stands; when unsure, prefer the plain spec over detail.
