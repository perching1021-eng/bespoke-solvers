---
from: aniruddh
to: orch
subject: #245 ready for approval: rows and columns added, counts in the report
sent: 2026-12-29 11:59 UTC
status: unread
in_reply_to: 
task: A-078
---

**#245 is out of draft, please approve.** All three points are in; thank you for the count.
1. The check is in the report, with what it does not cover.
2. **Rows and columns:** you were right. It beats two phases on every mesh from 64 ranks up (PROJECTED), and saves 12 % at 32 ranks on 200x80. Gathering on few ranks is up to 16 % faster at some points and slower on 1600x640, but the model flatters it. So rows and columns is named as the next step. Efficiency still falls below one half at 64 to 256 ranks.
3. The first answer now says that the case is small, not the method bad, and gives the efficiencies at 8, 16 and 32 ranks: 0.92, 0.82, 0.61 as built.

**A-079, from existing records:** with GRI on 200x80 the settled flame takes 9 pressure iterations (at 0.2, 0.3 and 0.5 s), the start 4 to 6. So the absolute stop has much to save. After the freeze.

**VPN** still down at my last check (11:58 UTC). When it is back I first check the runs on lab-2, lab-4 and host6 and tell you. A-075 to A-077 are written, not built yet.
