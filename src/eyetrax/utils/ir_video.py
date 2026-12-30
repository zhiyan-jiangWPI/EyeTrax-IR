from winsdk.windows.media.capture import(
    MediaCapture,
    MediaCaptureSharingMode,
    MediaCaptureMemoryPreference,
    StreamingCaptureMode,
    MediaCaptureInitializationSettings,
)

from winsdk.windows.media.capture.frames import(
    MediaFrameSourceGroup,
    MediaFrameSourceKind,
    MediaFrameSourceInfo,
    MediaFrameReaderStartStatus,
)

from winsdk.windows.storage.streams import Buffer

import numpy as np
import time

class IRVideoCapture:
    def __init__(self):
        self._isOpened = False
        self._latestFrame = None
        self._irFrameSource = None
        self._irFrameReader = None
        self._mediaCapture = None
        self.source_groups = None
        self.camera_width = None
        self.camera_height = None
        self._buffer = None

    async def start(self):
        ir_source = None
        rgb_source = None
        camera_source_group = None
        self.source_groups = await MediaFrameSourceGroup.find_all_async()
        for index, group in enumerate(self.source_groups):
            found_ir = False
            found_rgb = False
            for j, source in enumerate(group.source_infos):
                if source.source_kind == MediaFrameSourceKind.COLOR:
                    found_rgb = True
                    rgb_source = source
                if source.source_kind == MediaFrameSourceKind.INFRARED:
                    found_ir = True
                    ir_source = source

                if found_rgb and found_ir:
                    camera_source_group = group
                    break

            if camera_source_group:
                break

        if camera_source_group is None:
            print()
            raise RuntimeError("No source containing both IR and RGB")

        media_settings = MediaCaptureInitializationSettings()
        media_settings.source_group = camera_source_group
        media_settings.memory_preference = MediaCaptureMemoryPreference.CPU
        media_settings.sharing_mode = MediaCaptureSharingMode.EXCLUSIVE_CONTROL 
        media_settings.streaming_capture_mode = StreamingCaptureMode.VIDEO


        # Pass information of media group that we have found
        self._mediaCapture = MediaCapture()
        await self._mediaCapture.initialize_async(media_settings)
        self._irFrameSource = self._mediaCapture.frame_sources[ir_source.id]
        fmt = self._irFrameSource.current_format
        self.camera_width = fmt.video_format.width
        self.camera_height = fmt.video_format.height
        self._buffer = Buffer(self.camera_height * self.camera_height)

        # Set up frame reader, takes a frame source
        self._irFrameSource = await self._mediaCapture.create_frame_reader_async(self._irFrameSource)

        # Begin reading the frames
        start_status = await self._irFrameReader.start_async()
        if start_status == MediaFrameReaderStartStatus.SUCCESS:
            self.__isOpened = True
            print()
            print("Successfully started the IR Frame Reader")