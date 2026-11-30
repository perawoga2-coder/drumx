# Drum X for the M-VAVE FM-1

A test build of a drum-first firmware by Maker Hip, built from the STACK firmware. Eight tracks, 89 built-in sounds (drums, percussion, basses), a 64-step sequencer with four pattern slots, a hi-hat helper (drum and bass, psytrance, psy ambient) and 15 effects.

    base/tools/build.py app --host                         # the simulator (any C compiler)
    app/build/host/drumx_host app/tests/basic.txt app/build/host
    base/tools/setup_toolchain.sh                          # JieLi's toolchain and three SDK files (needs their hosts)
    base/tools/build.py app --release "$(cat VERSION)"     # app/build/drumx-VERSION.fwsc (the version is the file VERSION)

The GitHub Actions workflow (`.github/workflows/drumx-firmware.yml`) runs the tests, builds the device image and the web emulator.
See `LICENSING.md`, `CREDITS.md` and `app/SOUNDS.md`. `base/` is fm1-base (`BASE_COMMITS.txt`), unchanged.
