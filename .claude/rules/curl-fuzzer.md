---
paths:
  - "curl-fuzzer/**"
---

## curl-fuzzer

### Running
```bash
cd curl-fuzzer
./install.sh          # install AFL++, LLVM 15, build deps (run once)
./build_asan.sh       # build ASAN-instrumented curl (crash detection)
./build_afl.sh        # build AFL++-instrumented curl (coverage)
./run_afl.sh url      # start fuzzing; also: cookies, socks5
./validate_cve38545.py  # reproduce CVE-2023-38545
```
`run_afl.sh` requires root for system tuning (`/proc/sys/kernel/core_pattern`, CPU governor).

### Architecture
- Three harnesses in `harnesses/`: `fuzz_url.c` (URL parsing), `fuzz_cookies.c` (cookie handling), `fuzz_socks5.c` (SOCKS5 hostname — target for CVE-2023-38545).
- ASAN build finds crashes; AFL++ build explores coverage space. Use ASAN first to confirm a crash, then AFL++ for discovery.
- `fuzz_socks5.c` uses a socketpair + POSIX thread greeter to drive curl's SOCKS5 state machine through handshake stages.
- Crashes output to `crashes/<harness>-<timestamp>/`; deduplicate by stack trace, not count.
- `curl-fuzzing-plan.html` at repo root is a standalone research planning doc (open in browser) — not part of the build.
