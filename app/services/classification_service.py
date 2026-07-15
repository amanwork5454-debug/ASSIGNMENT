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


class CategoryService:
    def __init__(self, ocr_adapter: OCRAdapter | None = None) -> None:
        self.ocr_adapter = ocr_adapter or OCRAdapter()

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
        if any(word in corpus for word in ["selfie", "portrait", "face", "person", "family"]):
            return Category.PEOPLE, ocr_text
        return Category.OTHER, ocr_text
