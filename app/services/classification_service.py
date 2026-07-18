from __future__ import annotations

from app.db.models import Category


class OCRAdapter:
    def extract_text(self, file_path: str) -> str:
        try:
            import pytesseract
            from PIL import Image

            return pytesseract.image_to_string(Image.open(file_path)).strip()
        except Exception:
            return ""


class FaceDetectionAdapter:
    """Real face detection using OpenCV's Haar Cascade classifier.

    This looks at actual pixel data (not filenames or OCR text) to decide
    whether a photo contains a human face.
    """

    _cascade = None

    @classmethod
    def _get_cascade(cls):
        if cls._cascade is None:
            import cv2

            cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            cls._cascade = cv2.CascadeClassifier(cascade_path)
        return cls._cascade

    def contains_face(self, file_path: str) -> bool:
        try:
            import cv2

            image = cv2.imread(file_path)
            if image is None:
                return False
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = self._get_cascade().detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40)
            )
            return len(faces) > 0
        except Exception:
            # If OpenCV isn't available or the file can't be read, fall back
            # to "no face detected" rather than crashing ingestion.
            return False


class CategoryService:
    def __init__(
        self,
        ocr_adapter: OCRAdapter | None = None,
        face_adapter: FaceDetectionAdapter | None = None,
    ) -> None:
        self.ocr_adapter = ocr_adapter or OCRAdapter()
        self.face_adapter = face_adapter or FaceDetectionAdapter()

    def categorize(self, file_name: str, file_path: str) -> tuple[Category, str]:
        ocr_text = self.ocr_adapter.extract_text(file_path)
        corpus = f"{file_name.lower()} {ocr_text.lower()}"

        if any(word in corpus for word in ["prescription", "rx", "medicine", "pharmacy"]):
            return Category.PRESCRIPTIONS, ocr_text
        if any(word in corpus for word in ["receipt", "invoice", "gst", "amount due"]):
            return Category.RECEIPTS, ocr_text
        if any(word in corpus for word in ["document", "passport", "aadhar", "license", "statement"]):
            return Category.DOCUMENTS, ocr_text
        if any(word in corpus for word in ["cat", "dog", "pet", "puppy", "kitten"]):
            return Category.PETS, ocr_text
        if any(word in corpus for word in ["trip", "travel", "vacation", "flight", "beach", "hotel"]):
            return Category.TRAVEL, ocr_text
        # Real image-content check: does the photo actually contain a face?
        # This runs regardless of filename, unlike the keyword checks above.
        if self.face_adapter.contains_face(file_path):
            return Category.PEOPLE, ocr_text
        if any(word in corpus for word in ["selfie", "portrait", "face", "person", "family"]):
            return Category.PEOPLE, ocr_text
        return Category.OTHER, ocr_text
