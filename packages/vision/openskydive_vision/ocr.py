from dataclasses import dataclass
from io import BytesIO
from typing import Protocol


@dataclass
class TextRegion:
    text: str
    confidence: float
    x: int
    y: int
    width: int
    height: int


@dataclass
class OCRResult:
    text: str
    regions: list[TextRegion]


class OCREngine(Protocol):
    def extract(self, image_bytes: bytes) -> OCRResult:
        ...


class TesseractOCR:
    """Optional OCR backend requiring Pillow and pytesseract."""

    def __init__(self, language: str = "eng"):
        self.language = language

    def extract(self, image_bytes: bytes) -> OCRResult:
        try:
            from PIL import Image
            import pytesseract
            from pytesseract import Output
        except ImportError as error:
            raise RuntimeError(
                "Install Pillow and pytesseract to use TesseractOCR."
            ) from error

        image = Image.open(BytesIO(image_bytes)).convert("RGB")

        data = pytesseract.image_to_data(
            image,
            lang=self.language,
            output_type=Output.DICT,
        )

        regions = []

        for index, raw_text in enumerate(data["text"]):
            text = raw_text.strip()

            if not text:
                continue

            try:
                confidence = float(data["conf"][index])
            except (ValueError, TypeError):
                continue

            if confidence < 0:
                continue

            regions.append(
                TextRegion(
                    text=text,
                    confidence=confidence,
                    x=int(data["left"][index]),
                    y=int(data["top"][index]),
                    width=int(data["width"][index]),
                    height=int(data["height"][index]),
                )
            )

        return OCRResult(
            text=" ".join(region.text for region in regions),
            regions=regions,
        )
