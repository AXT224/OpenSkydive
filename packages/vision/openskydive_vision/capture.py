from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol


@dataclass
class ScreenFrame:
    image_bytes: bytes
    captured_at: datetime
    source: str


class ScreenCapture(Protocol):
    def capture(self) -> ScreenFrame:
        ...


class FileCapture:
    """Loads an existing image for development and testing."""

    def __init__(self, image_path: str):
        self.image_path = Path(image_path)

    def capture(self) -> ScreenFrame:
        if not self.image_path.is_file():
            raise FileNotFoundError(self.image_path)

        return ScreenFrame(
            image_bytes=self.image_path.read_bytes(),
            captured_at=datetime.now(timezone.utc),
            source=str(self.image_path),
        )
