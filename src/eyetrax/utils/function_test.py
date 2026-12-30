from winsdk.windows.media.capture import(
    MediaCapture,
    MediaCaptureSharingMode,
    MediaCaptureMemoryPreference,
    StreamingCaptureMode,
    MediaCaptureInitializationSettings,
    MediaStreamType
)

from winsdk.windows.media.capture.frames import(
    MediaFrameSourceGroup,
    MediaFrameSourceKind,
    MediaFrameSourceInfo,
    MediaFrameReaderStartStatus,
)

from winsdk.windows.media.mediaproperties import VideoEncodingProperties

import asyncio

async def main():
    ir_source = None
    rgb_source = None
    camera_source_group = None
    source_groups = await MediaFrameSourceGroup.find_all_async()
    for index, group in enumerate(source_groups):
        found_ir = False
        found_rgb = False
        for j, source in enumerate(group.source_infos):
            if source.source_kind == MediaFrameSourceKind.COLOR:
                found_rgb = True
                rgb_source = source
            if source.source_kind == MediaFrameSourceKind.INFRARED:
                found_ir = True
                ir_source = source

            if found_rgb:
                camera_source_group = group
                break

        if camera_source_group:
            break

    if camera_source_group is None:
        print()
        raise RuntimeError("No source containing RGB channel")
    else:
        print(camera_source_group)
        print(f"Using device {camera_source_group.display_name}")
        print("------------------------------------------------")
        
    media_settings = MediaCaptureInitializationSettings()
    media_settings.video_device_id = rgb_source.device_information.id
    media_settings.memory_preference = MediaCaptureMemoryPreference.CPU
    media_settings.sharing_mode = MediaCaptureSharingMode.EXCLUSIVE_CONTROL 
    media_settings.streaming_capture_mode = StreamingCaptureMode.VIDEO

    mediaCapture = MediaCapture()
    await mediaCapture.initialize_async(media_settings)
    rgbFrameSource = mediaCapture.frame_sources[rgb_source.id]
    print(f"There are {len(rgbFrameSource.supported_formats)} avaliable formats for {camera_source_group.display_name}:")
    for i, fmt in enumerate(rgbFrameSource.supported_formats):
        print (f"Video width X height: {fmt.video_format.width} X {fmt.video_format.height}")

if __name__ == "__main__":
    asyncio.run(main())