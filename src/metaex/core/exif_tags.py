"""Tag names and value tables for EXIF / TIFF IFDs."""

from __future__ import annotations

# Baseline / extended TIFF tags as used in IFD0 and IFD1.
TIFF_TAGS = {
    0x000B: "ProcessingSoftware",
    0x00FE: "NewSubfileType",
    0x00FF: "SubfileType",
    0x0100: "ImageWidth",
    0x0101: "ImageLength",
    0x0102: "BitsPerSample",
    0x0103: "Compression",
    0x0106: "PhotometricInterpretation",
    0x010A: "FillOrder",
    0x010D: "DocumentName",
    0x010E: "ImageDescription",
    0x010F: "Make",
    0x0110: "Model",
    0x0111: "StripOffsets",
    0x0112: "Orientation",
    0x0115: "SamplesPerPixel",
    0x0116: "RowsPerStrip",
    0x0117: "StripByteCounts",
    0x011A: "XResolution",
    0x011B: "YResolution",
    0x011C: "PlanarConfiguration",
    0x011D: "PageName",
    0x0128: "ResolutionUnit",
    0x012D: "TransferFunction",
    0x0131: "Software",
    0x0132: "DateTime",
    0x013B: "Artist",
    0x013C: "HostComputer",
    0x013E: "WhitePoint",
    0x013F: "PrimaryChromaticities",
    0x0201: "JPEGInterchangeFormat",
    0x0202: "JPEGInterchangeFormatLength",
    0x0211: "YCbCrCoefficients",
    0x0212: "YCbCrSubSampling",
    0x0213: "YCbCrPositioning",
    0x0214: "ReferenceBlackWhite",
    0x02BC: "XMLPacket",
    0x4746: "Rating",
    0x4749: "RatingPercent",
    0x8298: "Copyright",
    0x83BB: "IPTC-NAA",
    0x8649: "PhotoshopSettings",
    0x8769: "ExifIFDPointer",
    0x8773: "InterColorProfile",
    0x8825: "GPSInfoIFDPointer",
    0x9C9B: "XPTitle",
    0x9C9C: "XPComment",
    0x9C9D: "XPAuthor",
    0x9C9E: "XPKeywords",
    0x9C9F: "XPSubject",
    0xA480: "GDALMetadata",
    0xC4A5: "PrintImageMatching",
    0xC612: "DNGVersion",
    0xC614: "UniqueCameraModel",
    0xEA1C: "Padding",
}

# Tags of the Exif sub-IFD (0x8769).
EXIF_TAGS = {
    0x829A: "ExposureTime",
    0x829D: "FNumber",
    0x8822: "ExposureProgram",
    0x8824: "SpectralSensitivity",
    0x8827: "ISOSpeedRatings",
    0x8828: "OECF",
    0x8830: "SensitivityType",
    0x8831: "StandardOutputSensitivity",
    0x8832: "RecommendedExposureIndex",
    0x8833: "ISOSpeed",
    0x9000: "ExifVersion",
    0x9003: "DateTimeOriginal",
    0x9004: "DateTimeDigitized",
    0x9010: "OffsetTime",
    0x9011: "OffsetTimeOriginal",
    0x9012: "OffsetTimeDigitized",
    0x9101: "ComponentsConfiguration",
    0x9102: "CompressedBitsPerPixel",
    0x9201: "ShutterSpeedValue",
    0x9202: "ApertureValue",
    0x9203: "BrightnessValue",
    0x9204: "ExposureBiasValue",
    0x9205: "MaxApertureValue",
    0x9206: "SubjectDistance",
    0x9207: "MeteringMode",
    0x9208: "LightSource",
    0x9209: "Flash",
    0x920A: "FocalLength",
    0x9214: "SubjectArea",
    0x927C: "MakerNote",
    0x9286: "UserComment",
    0x9290: "SubSecTime",
    0x9291: "SubSecTimeOriginal",
    0x9292: "SubSecTimeDigitized",
    0x9400: "Temperature",
    0x9401: "Humidity",
    0x9402: "Pressure",
    0x9403: "WaterDepth",
    0x9404: "Acceleration",
    0x9405: "CameraElevationAngle",
    0xA000: "FlashpixVersion",
    0xA001: "ColorSpace",
    0xA002: "PixelXDimension",
    0xA003: "PixelYDimension",
    0xA004: "RelatedSoundFile",
    0xA005: "InteroperabilityIFDPointer",
    0xA20B: "FlashEnergy",
    0xA20E: "FocalPlaneXResolution",
    0xA20F: "FocalPlaneYResolution",
    0xA210: "FocalPlaneResolutionUnit",
    0xA214: "SubjectLocation",
    0xA215: "ExposureIndex",
    0xA217: "SensingMethod",
    0xA300: "FileSource",
    0xA301: "SceneType",
    0xA302: "CFAPattern",
    0xA401: "CustomRendered",
    0xA402: "ExposureMode",
    0xA403: "WhiteBalance",
    0xA404: "DigitalZoomRatio",
    0xA405: "FocalLengthIn35mmFilm",
    0xA406: "SceneCaptureType",
    0xA407: "GainControl",
    0xA408: "Contrast",
    0xA409: "Saturation",
    0xA40A: "Sharpness",
    0xA40B: "DeviceSettingDescription",
    0xA40C: "SubjectDistanceRange",
    0xA420: "ImageUniqueID",
    0xA430: "CameraOwnerName",
    0xA431: "BodySerialNumber",
    0xA432: "LensSpecification",
    0xA433: "LensMake",
    0xA434: "LensModel",
    0xA435: "LensSerialNumber",
    0xA436: "ImageTitle",
    0xA437: "Photographer",
    0xA438: "ImageEditor",
    0xA439: "CameraFirmware",
    0xA43A: "RAWDevelopingSoftware",
    0xA43B: "ImageEditingSoftware",
    0xA43C: "MetadataEditingSoftware",
    0xA460: "CompositeImage",
    0xA461: "SourceImageNumberOfCompositeImage",
    0xA462: "SourceExposureTimesOfCompositeImage",
    0xA500: "Gamma",
}

# Tags of the Interoperability IFD (0xA005).
INTEROP_TAGS = {
    0x0001: "InteroperabilityIndex",
    0x0002: "InteroperabilityVersion",
    0x1000: "RelatedImageFileFormat",
    0x1001: "RelatedImageWidth",
    0x1002: "RelatedImageLength",
}

# Tags of the GPS IFD (0x8825).
GPS_TAGS = {
    0x0000: "GPSVersionID",
    0x0001: "GPSLatitudeRef",
    0x0002: "GPSLatitude",
    0x0003: "GPSLongitudeRef",
    0x0004: "GPSLongitude",
    0x0005: "GPSAltitudeRef",
    0x0006: "GPSAltitude",
    0x0007: "GPSTimeStamp",
    0x0008: "GPSSatellites",
    0x0009: "GPSStatus",
    0x000A: "GPSMeasureMode",
    0x000B: "GPSDOP",
    0x000C: "GPSSpeedRef",
    0x000D: "GPSSpeed",
    0x000E: "GPSTrackRef",
    0x000F: "GPSTrack",
    0x0010: "GPSImgDirectionRef",
    0x0011: "GPSImgDirection",
    0x0012: "GPSMapDatum",
    0x0013: "GPSDestLatitudeRef",
    0x0014: "GPSDestLatitude",
    0x0015: "GPSDestLongitudeRef",
    0x0016: "GPSDestLongitude",
    0x0017: "GPSDestBearingRef",
    0x0018: "GPSDestBearing",
    0x0019: "GPSDestDistanceRef",
    0x001A: "GPSDestDistance",
    0x001B: "GPSProcessingMethod",
    0x001C: "GPSAreaInformation",
    0x001D: "GPSDateStamp",
    0x001E: "GPSDifferential",
    0x001F: "GPSHPositioningError",
}

MAIN_TAGS = {**TIFF_TAGS, **EXIF_TAGS}

# Tags that describe the structure of the file rather than the photo; they
# are used by the parser and not listed as metadata.
STRUCTURAL_TAGS = {0x8769, 0x8825, 0xA005, 0x0201, 0x0202}

XP_TAGS = {0x9C9B, 0x9C9C, 0x9C9D, 0x9C9E, 0x9C9F}

SENSITIVE_NAMES = {
    "Make", "Model", "BodySerialNumber", "LensSerialNumber", "CameraOwnerName",
    "Artist", "Copyright", "Software", "HostComputer", "ImageUniqueID",
    "UserComment", "MakerNote", "ImageDescription", "Photographer", "ImageEditor",
    "ImageTitle", "ProcessingSoftware", "DocumentName", "UniqueCameraModel",
    "CameraFirmware", "RAWDevelopingSoftware", "ImageEditingSoftware",
    "MetadataEditingSoftware",
}


def is_gps_name(name: str) -> bool:
    """A position, however the program spells it: GPSLatitude (Exif),
    GpsLatitude and GpsLongtitude (DJI drones), Latitude (Skydio drones)."""
    name = name.lower()
    return name.startswith("gps") or any(
        word in name for word in ("latitude", "longitude", "longtitude"))


def is_sensitive_name(name: str) -> bool:
    """Sensitive if it identifies a person, device or software, or is a date/time."""
    return (
        name in SENSITIVE_NAMES
        or name.startswith("XP")
        or "DateTime" in name
        or name.startswith(("OffsetTime", "SubSecTime"))
    )


ORIENTATION = {
    1: "Horizontal (normal)",
    2: "Mirrored horizontally",
    3: "Rotated 180 degrees",
    4: "Mirrored vertically",
    5: "Mirrored horizontally, then rotated 270 degrees clockwise",
    6: "Rotated 90 degrees clockwise",
    7: "Mirrored horizontally, then rotated 90 degrees clockwise",
    8: "Rotated 270 degrees clockwise",
}

ENUMS = {
    0x0103: {1: "Uncompressed", 6: "JPEG (old-style)", 7: "JPEG"},
    0x0112: ORIENTATION,
    0x0128: {1: "None", 2: "inches", 3: "centimeters"},
    0x0213: {1: "Centered", 2: "Co-sited"},
    0x8822: {0: "Not defined", 1: "Manual", 2: "Normal program", 3: "Aperture priority",
             4: "Shutter priority", 5: "Creative program", 6: "Action program",
             7: "Portrait mode", 8: "Landscape mode"},
    0x9207: {0: "Unknown", 1: "Average", 2: "Center-weighted average", 3: "Spot",
             4: "Multi-spot", 5: "Pattern", 6: "Partial", 255: "Other"},
    0x9208: {0: "Unknown", 1: "Daylight", 2: "Fluorescent", 3: "Tungsten", 4: "Flash",
             9: "Fine weather", 10: "Cloudy weather", 11: "Shade", 17: "Standard light A",
             18: "Standard light B", 19: "Standard light C", 255: "Other"},
    0xA001: {1: "sRGB", 0xFFFF: "Uncalibrated"},
    0xA210: {1: "None", 2: "inches", 3: "centimeters"},
    0xA217: {1: "Not defined", 2: "One-chip color area", 3: "Two-chip color area",
             4: "Three-chip color area", 5: "Color sequential area", 7: "Trilinear",
             8: "Color sequential linear"},
    0xA401: {0: "Normal", 1: "Custom"},
    0xA402: {0: "Auto", 1: "Manual", 2: "Auto bracket"},
    0xA403: {0: "Auto", 1: "Manual"},
    0xA406: {0: "Standard", 1: "Landscape", 2: "Portrait", 3: "Night scene"},
}
