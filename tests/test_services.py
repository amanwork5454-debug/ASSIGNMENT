from app.services.classification_service import CategoryService
from app.services.hash_service import HashService


def test_sha256_is_stable(tmp_path):
    file_path = tmp_path / "x.txt"
    file_path.write_text("hello")

    first = HashService.sha256_for_file(str(file_path))
    second = HashService.sha256_for_file(str(file_path))
    assert first == second
    assert len(first) == 64


def test_category_rules_prescription():
    service = CategoryService()
    category, _ = service.categorize("my_prescription.jpg", "missing.jpg")
    assert category.value == "prescriptions"
