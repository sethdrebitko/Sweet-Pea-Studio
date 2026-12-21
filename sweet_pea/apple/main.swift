#if canImport(FoundationModels)
import FoundationModels
#endif

func onDeviceModelStatus() -> String {
    #if canImport(FoundationModels)
    guard #available(macOS 26, iOS 26, visionOS 26, *) else {
        return "unsupported_os"
    }

    switch SystemLanguageModel.default.availability {
    case .available:
        return "available"
    case .unavailable(.deviceNotEligible):
        return "device_not_eligible"
    case .unavailable(.appleIntelligenceNotEnabled):
        return "apple_intelligence_disabled"
    case .unavailable(.modelNotReady):
        return "model_not_ready"
    default:
        return "unavailable"
    }
    #else
    return "unsupported_sdk"
    #endif
}

print(onDeviceModelStatus())
