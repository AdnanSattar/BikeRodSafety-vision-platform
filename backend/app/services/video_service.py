"""Video processing service using OpenCV."""

import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Generator

import cv2
import numpy as np

from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class VideoMetadata:
    """Metadata about a video file."""

    path: Path
    width: int
    height: int
    fps: float
    total_frames: int
    duration_seconds: float
    codec: str

    @property
    def duration_ms(self) -> float:
        """Get duration in milliseconds."""
        return self.duration_seconds * 1000


@dataclass
class VideoFrame:
    """A single video frame with metadata."""

    frame: np.ndarray
    index: int
    timestamp_ms: float


class VideoService:
    """Service for video file operations."""

    def __init__(self) -> None:
        """Initialize video service."""
        self._temp_dir = Path(tempfile.gettempdir()) / "rodsafe_videos"
        self._temp_dir.mkdir(exist_ok=True)

    def get_metadata(self, video_path: Path | str) -> VideoMetadata:
        """
        Get metadata for a video file.

        Args:
            video_path: Path to video file

        Returns:
            VideoMetadata object

        Raises:
            ValueError: If video cannot be opened
        """
        video_path = Path(video_path)
        cap = cv2.VideoCapture(str(video_path))

        if not cap.isOpened():
            raise ValueError(f"Failed to open video: {video_path}")

        try:
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))

            # Decode fourcc to string
            codec = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])

            duration = total_frames / fps if fps > 0 else 0

            return VideoMetadata(
                path=video_path,
                width=width,
                height=height,
                fps=fps,
                total_frames=total_frames,
                duration_seconds=duration,
                codec=codec,
            )
        finally:
            cap.release()

    def extract_frames(
        self,
        video_path: Path | str,
        frame_skip: int = 1,
        max_frames: int | None = None,
        resize: tuple[int, int] | None = None,
    ) -> Generator[VideoFrame, None, None]:
        """
        Extract frames from a video file.

        Args:
            video_path: Path to video file
            frame_skip: Process every Nth frame (1 = all frames)
            max_frames: Maximum frames to extract
            resize: Optional (width, height) to resize frames

        Yields:
            VideoFrame objects
        """
        video_path = Path(video_path)
        cap = cv2.VideoCapture(str(video_path))

        if not cap.isOpened():
            raise ValueError(f"Failed to open video: {video_path}")

        try:
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_index = 0
            frames_yielded = 0

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Skip frames
                if frame_index % frame_skip != 0:
                    frame_index += 1
                    continue

                # Check max frames
                if max_frames and frames_yielded >= max_frames:
                    break

                # Resize if requested
                if resize:
                    frame = cv2.resize(frame, resize)

                # Calculate timestamp
                timestamp_ms = (frame_index / fps) * 1000 if fps > 0 else 0

                yield VideoFrame(
                    frame=frame,
                    index=frame_index,
                    timestamp_ms=timestamp_ms,
                )

                frames_yielded += 1
                frame_index += 1

        finally:
            cap.release()

    def extract_frame_at(
        self,
        video_path: Path | str,
        frame_index: int,
    ) -> np.ndarray:
        """
        Extract a specific frame from a video.

        Args:
            video_path: Path to video file
            frame_index: Index of frame to extract

        Returns:
            Frame as numpy array (BGR)

        Raises:
            ValueError: If frame cannot be extracted
        """
        video_path = Path(video_path)
        cap = cv2.VideoCapture(str(video_path))

        if not cap.isOpened():
            raise ValueError(f"Failed to open video: {video_path}")

        try:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
            ret, frame = cap.read()

            if not ret:
                raise ValueError(f"Failed to read frame {frame_index}")

            return frame
        finally:
            cap.release()

    def extract_frame_at_time(
        self,
        video_path: Path | str,
        timestamp_ms: float,
    ) -> np.ndarray:
        """
        Extract frame at a specific timestamp.

        Args:
            video_path: Path to video file
            timestamp_ms: Timestamp in milliseconds

        Returns:
            Frame as numpy array (BGR)
        """
        video_path = Path(video_path)
        cap = cv2.VideoCapture(str(video_path))

        if not cap.isOpened():
            raise ValueError(f"Failed to open video: {video_path}")

        try:
            cap.set(cv2.CAP_PROP_POS_MSEC, timestamp_ms)
            ret, frame = cap.read()

            if not ret:
                raise ValueError(f"Failed to read frame at {timestamp_ms}ms")

            return frame
        finally:
            cap.release()

    def create_annotated_video(
        self,
        video_path: Path | str,
        output_path: Path | str,
        annotate_fn,
        frame_skip: int = 1,
        codec: str = "mp4v",
    ) -> Path:
        """
        Create annotated video with custom annotation function.

        Args:
            video_path: Input video path
            output_path: Output video path
            annotate_fn: Function that takes frame and returns annotated frame
            frame_skip: Process every Nth frame
            codec: Output video codec

        Returns:
            Path to output video
        """
        video_path = Path(video_path)
        output_path = Path(output_path)

        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        metadata = self.get_metadata(video_path)

        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise RuntimeError(f"Failed to open video: {video_path}")

        fourcc = cv2.VideoWriter_fourcc(*codec)
        out = cv2.VideoWriter(
            str(output_path),
            fourcc,
            metadata.fps,
            (metadata.width, metadata.height),
        )

        if not out.isOpened():
            cap.release()
            raise RuntimeError(f"Failed to create video writer with codec '{codec}'")

        try:
            frame_index = 0
            last_annotated = None

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                if frame_index % frame_skip == 0:
                    # Annotate this frame
                    last_annotated = annotate_fn(frame, frame_index)
                    out.write(last_annotated)
                else:
                    # Use last annotated frame or original
                    out.write(last_annotated if last_annotated is not None else frame)

                frame_index += 1

        finally:
            cap.release()
            out.release()

        logger.info(f"Created annotated video: {output_path}")
        return output_path

    def convert_to_h264(
        self,
        input_path: Path | str,
        output_path: Path | str | None = None,
    ) -> Path:
        """
        Convert video to H.264 codec for browser compatibility.

        Args:
            input_path: Input video path
            output_path: Output video path (defaults to input with .h264.mp4 suffix)

        Returns:
            Path to converted video
        """
        input_path = Path(input_path)
        if output_path is None:
            output_path = input_path.with_suffix(".h264.mp4")
        else:
            output_path = Path(output_path)

        # Use FFmpeg to convert to H.264
        cmd = [
            "ffmpeg",
            "-y",  # Overwrite output
            "-i", str(input_path),
            "-c:v", "libx264",  # H.264 codec
            "-preset", "fast",  # Encoding speed/quality tradeoff
            "-crf", "23",  # Quality (lower = better, 23 is default)
            "-c:a", "aac",  # Audio codec
            "-movflags", "+faststart",  # Enable streaming
            str(output_path),
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
            )
            if result.returncode != 0:
                logger.error(f"FFmpeg conversion failed: {result.stderr}")
                raise RuntimeError(f"FFmpeg conversion failed: {result.stderr}")
            
            logger.info(f"Converted video to H.264: {output_path}")
            return output_path
        except subprocess.TimeoutExpired:
            raise RuntimeError("Video conversion timed out")

    async def save_upload(
        self,
        content: bytes,
        filename: str,
    ) -> Path:
        """
        Save uploaded video to temporary location.

        Args:
            content: Video file content
            filename: Original filename

        Returns:
            Path to saved file
        """
        # Sanitize filename
        safe_name = Path(filename).name
        output_path = self._temp_dir / f"{id(content)}_{safe_name}"

        with open(output_path, "wb") as f:
            f.write(content)

        logger.info(f"Saved uploaded video: {output_path}")
        return output_path

    def cleanup_temp_files(self, max_age_hours: int = 24) -> int:
        """
        Clean up old temporary files.

        Args:
            max_age_hours: Maximum file age in hours

        Returns:
            Number of files deleted
        """
        import time

        deleted = 0
        max_age_seconds = max_age_hours * 3600
        now = time.time()

        for file in self._temp_dir.iterdir():
            if file.is_file():
                age = now - file.stat().st_mtime
                if age > max_age_seconds:
                    file.unlink()
                    deleted += 1

        if deleted > 0:
            logger.info(f"Cleaned up {deleted} temporary files")

        return deleted


# Global video service instance
_video_service: VideoService | None = None


def get_video_service() -> VideoService:
    """Get the global video service instance."""
    global _video_service
    if _video_service is None:
        _video_service = VideoService()
    return _video_service
