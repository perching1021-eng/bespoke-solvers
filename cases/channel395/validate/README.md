# Validation: `compare.py`

```bash
python3 compare.py --ref ../reference/data --sim profile.csv --label ours --out results/val-ours
python3 compare.py --ref ../reference/data --sim of.csv --sim ours.csv --label OF --label ours --out results/val-both
python3 compare.py --self-test                       # synthetic data; runs in CI
python3 compare.py --self-test-real --ref ../reference/data   # sanity checks on the real MKM files (T-003)
```
Input contract: `docs/validation-protocol.md` §3. Outputs: a table on stdout, `errors.json`, and
`profiles.png` if matplotlib is available. Record validation runs with `collab.py run add <out> --slug ...`.
Sign convention: `uv` is in the lower-half convention (negative near the bottom wall), the same as the DNS.
