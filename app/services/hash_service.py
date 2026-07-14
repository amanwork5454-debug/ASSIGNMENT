from __future__ import annotations

import hashlib

import imagehash
from PIL import Image


class HashService:
    @staticmethod
    def sha256_for_file(path: str) -> str:
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(8192), b""):
                digest.update(chunk)
        return digest.hexdigest()

    @staticmethod
    def phash_for_file(path: str) -> str:
        with Image.open(path) as image:
            return str(imagehash.phash(image))

    @staticmethod
    def phash_distance(phash_a: str, phash_b: str) -> int:
        return imagehash.hex_to_hash(phash_a) - imagehash.hex_to_hash(phash_b)
