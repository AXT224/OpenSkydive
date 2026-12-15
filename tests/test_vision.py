import unittest
from datetime import datetime, timezone

from openskydive_vision import (
    ScreenFrame,
    TextRegion,
    OCRResult,
    VisionService,
)


class FakeCapture:
    def capture(self):
        return ScreenFrame(
            image_bytes=b"fake-image-data",
            captured_at=datetime.now(timezone.utc),
            source="test-screen",
        )


class FakeOCR:
    def extract(self, image_bytes):
        return OCRResult(
            text="OpenSkydive",
            regions=[
                TextRegion(
                    text="OpenSkydive",
                    confidence=98.0,
                    x=10,
                    y=20,
                    width=120,
                    height=30,
                )
            ],
        )


class EmptyCapture:
    def capture(self):
        return ScreenFrame(
            image_bytes=b"",
            captured_at=datetime.now(timezone.utc),
            source="empty-screen",
        )


class VisionTests(unittest.TestCase):

    def setUp(self):
        self.vision = VisionService(
            capture=FakeCapture(),
            ocr=FakeOCR(),
        )

    def test_capture_source(self):
        result = self.vision.analyze()
        self.assertEqual(result.source, "test-screen")

    def test_ocr_extracts_text(self):
        result = self.vision.analyze()
        self.assertEqual(result.ocr.text, "OpenSkydive")

    def test_ocr_regions(self):
        result = self.vision.analyze()
        self.assertEqual(len(result.ocr.regions), 1)
        self.assertEqual(result.ocr.regions[0].confidence, 98.0)

    def test_empty_image_is_rejected(self):
        vision = VisionService(
            capture=EmptyCapture(),
            ocr=FakeOCR(),
        )

        with self.assertRaises(ValueError):
            vision.analyze()


if __name__ == "__main__":
    unittest.main()
