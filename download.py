"""Загрузка весов и языковых данных с проверкой SHA-256."""
import hashlib
import subprocess
from retrieval.paths import DATA

E5 = "https://huggingface.co/Xenova/multilingual-e5-small/resolve/main/"
OCR = "https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/"
FILES = {
    "models/model_quantized.onnx": (E5 + "onnx/model_quantized.onnx",
        "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193"),
    "models/tokenizer.json": (E5 + "tokenizer.json",
        "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"),
    "tessdata/eng.traineddata": (OCR + "eng.traineddata",
        "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2"),
    "tessdata/rus.traineddata": (OCR + "rus.traineddata",
        "e16e5e036cce1d9ec2b00063cf8b54472625b9e14d893a169e2b0dedeb4df225"),
}


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


if __name__ == "__main__":
    for name, (url, expected) in FILES.items():
        target = DATA / name
        if target.exists() and digest(target) == expected:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".part")
        subprocess.run(["curl", "-fL", "--retry", "2", url, "-o", str(tmp)], check=True)
        if digest(tmp) != expected:
            raise ValueError(f"Контрольная сумма не совпала для {name}")
        tmp.replace(target)
