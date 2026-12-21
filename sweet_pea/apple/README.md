# Apple Intelligence availability

This independent probe checks Apple's on-device text model. It reads no Blender data, submits no prompts and needs no ChatGPT account. Blender can start and run without this probe.

From the repository root with Xcode 26 or later selected, run the Mac check and type-check the two device targets.

```sh
out=$(mktemp -d)
xcrun swiftc sweet_pea/apple/main.swift -o "$out/probe" && "$out/probe"
xcrun --sdk iphoneos swiftc -target arm64-apple-ios18.0 -typecheck sweet_pea/apple/main.swift
xcrun --sdk xros swiftc -target arm64-apple-xros2.0 -typecheck sweet_pea/apple/main.swift
```

Only `available` indicates readiness. A successful process exit means the check ran. If the result is `model_not_ready`, check again later. For all other results keep the manual workflow available. Never silently reroute project data to a cloud provider.

The lower deployment targets exercise the availability guards at compile time. The model needs macOS, iPadOS or visionOS 26 or later and an eligible device. See [Apple’s availability guidance](https://developer.apple.com/documentation/foundationmodels/detecting-available-apple-foundation-models).

## First integration test

Call `onDeviceModelStatus()` from a native app on each platform, including a physical iPad and Vision Pro with the Mac off. On eligible devices, try suggesting a shot title from an artist-selected note. Require confirmation before renaming anything. On devices without the model, verify manual naming still works. The standalone check covers availability only.
