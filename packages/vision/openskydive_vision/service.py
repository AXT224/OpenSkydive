from dataclasses import dataclass
from datetime import datetime

from .capture import ScreenCapture
from .ocr import OCREngine, OCRResult


@dataclass
class VisionResult:
    source: str
    captured_at: datetime
    ocr: OCRResult


class VisionService:
    def __init__(
        self,
        capture: ScreenCapture,
        ocr: OCREngine,
    ):
        self.capture = capture
        self.ocr = ocr

    def analyze(self) -> VisionResult:
        frame = self.capture.capture()

        if not frame.image_bytes:
            raise ValueError("Captured image is empty.")

        ocr_result = self.ocr.extract(frame.image_bytes)

        return VisionResult(
            source=frame.source,
            captured_at=frame.captured_at,
            ocr=ocr_result,
        )
