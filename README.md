# zenfone-ios27 — ASUS Zenfone Max Plus M2 (ASUS_A001D)

> **Status: In Development — Not Booting Yet**
>
> Bring-up has just started. Nothing in this repository has booted on the device yet.

Experimental port of **XNU 12377** (iOS 26 / iOS 27.2) to the **ASUS Zenfone Max Plus M2 (`ASUS_A001D`)** — Qualcomm MSM8953 (Snapdragon 625, 8× Cortex-A53 ARMv8.0, Adreno 506).

## Notes
- This repository contains **only** kernel patches, build workflows, and open-source tools. No Apple firmware, IPSWs, root images, or device dumps are included.
- Built on top of Apple's open-source XNU, [wardevsa/ios-a5xelte](https://github.com/wardevsa/ios-a5xelte) (`herolte-ios26` XNU 12377 ARMv8.0 base), [coreycusick/ios-guacamole](https://github.com/coreycusick/ios-guacamole) (iOS 27.2 diffs), [OtVaL228/ios-sweet](https://github.com/OtVaL228/ios-sweet), and [blacktop/darwin-xnu-build](https://github.com/blacktop/darwin-xnu-build).
