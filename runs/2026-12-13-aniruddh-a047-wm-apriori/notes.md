# A-047 (analysis only): do the gates tolerate a wall model? **No, for a crude one** (pre-registered kill met)
`wm_apriori.py` recomputes compare.py's ε (own u_τ) on C1 R4 and R5 base profiles (face) with the y+ < 30 (and < 50) band replaced by
(a) the MKM DNS (a perfect wall model) and (b) a log law with zero fluctuations (a crude one). Output: `output.txt`.
- (b) exceeds the bars on C1 R4 (y+ < 30): u'+ 0.44 (bar 0.189), w'+ 0.31 (0.145), uv+ 0.30 (0.082), v'+ 0.197 (0.196). **Kill met**: WMLES stays research-only.
- (a) lowers every ε (u'+ 0.061 → 0.043 on R4): the y+ < 30 band carries 52 % of u'+ ε² and 58 % of uv+ ε² although it is about 8 % of the y-weight.
- So a wall model would have to reproduce the near-wall fluctuation profiles well, not just the wall stress. That rules out the cheap equilibrium models for these gates.
