---
paths:
  - "bitwarden-fuzz/**"
---

## bitwarden-fuzz

### Running
```bash
cd bitwarden-fuzz
./install.sh   # install AFL++, build deps
./build.sh     # build instrumented target
./run.sh       # start fuzzing
```

### Architecture
- Coverage-guided fuzzing harnesses for Bitwarden's crypto and parsing components using AFL++ + ASAN.
- `sdk/` contains the Bitwarden SDK source used as the fuzzing target.
- Has its own `.git` repo (separate from the Vibecoding monorepo).
