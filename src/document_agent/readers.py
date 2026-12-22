import csv
import io
import os
from dataclasses import dataclass
from pathlib import Path

import cv2
import pymupdf
import pytesseract
from dotenv import load_dotenv
from PIL import Image
from pypdf import PdfReader

load_dotenv()

tesseract_cmd = os.getenv("TESSERACT_CMD")
if tesseract_cmd:
    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

class UnsupportedFileError(Exception):
    pass

class NoExtractableTextError(Exception):
    pass

class OCRProcessingError(Exception):
    pass

@dataclass
class ReadResult:
    text: str
    page_count: int | None = None
    csv_headers: list[str] | None = None
    csv_rows: list[list[str]] | None = None
    page_texts: list[str] | None = None
    page_ocr_used: list[bool] | None = None

def read_text_file(path: Path) -> ReadResult:
    text = path.read_text(encoding="utf-8-sig")

    return ReadResult(
        text=text,
        page_count=1,
        page_texts=[text],
        page_ocr_used=[False],
    )

def read_csv_file(path: Path) -> ReadResult:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        rows = list(reader)

    if not rows or not rows[0] or all(not cell.strip() for cell in rows[0]):
        raise ValueError("CSV file is empty or has no header row.")

    headers = rows[0]

    for line_number, row in enumerate(rows[1:], start=2):
        if len(row) != len(headers):
            raise ValueError(
                f"Malformed CSV at row {line_number}: expected {len(headers)} columns, "
                f"found {len(row)}."
            )

    preview_rows = rows[1:6]
    preview = "\n".join(
        [", ".join(headers)] + [", ".join(row) for row in preview_rows]
    )

    full_text = "\n".join(", ".join(row) for row in rows)

    return ReadResult(
        text=preview,
        page_count=1,
        csv_headers=headers,
        csv_rows=preview_rows,
        page_texts=[full_text],
        page_ocr_used=[False],
    )

def extract_text_using_ocr(page: pymupdf.Page) -> str:
    pixmap = page.get_pixmap(dpi=200, alpha=False)
    image = Image.open(io.BytesIO(pixmap.tobytes("png")))

    return run_tesseract(image)

def run_tesseract(image: Image.Image, config: str = "") -> str:
    try:
        return pytesseract.image_to_string(
            image,
            config=config,
        ).strip()

    except pytesseract.pytesseract.TesseractNotFoundError as error:
        raise OCRProcessingError(
            "Tesseract OCR engine was not found. Check the TESSERACT_CMD setting."
        ) from error

    except pytesseract.pytesseract.TesseractError as error:
        raise OCRProcessingError(
            "Tesseract encountered an error while extracting text."
        ) from error

def run_tesseract_with_confidence(
    image: Image.Image,
    config: str = "",
) -> str:
    try:
        result = pytesseract.image_to_data(
            image,
            config=config,
            output_type=pytesseract.Output.DICT,
        )

    except pytesseract.pytesseract.TesseractNotFoundError as error:
        raise OCRProcessingError(
            "Tesseract OCR engine was not found. Check the TESSERACT_CMD setting."
        ) from error

    except pytesseract.pytesseract.TesseractError as error:
        raise OCRProcessingError(
            "Tesseract encountered an error while extracting text."
        ) from error

    words = []

    for word, confidence in zip(result["text"], result["conf"]):
        word = word.strip()

        if not word:
            continue

        try:
            confidence = float(confidence)
        except ValueError:
            return ""

        print(f"Detected word: {word!r}, Confidence: {confidence}")

        if confidence < 60:
            print("OCR rejected because confidence is below 60.")
            return ""

        words.append(word)

    if not words:
        return ""\\

    return " ".join(words)
   
def read_image_file(path: Path) -> ReadResult:
    image = cv2.imread(str(path))

    if image is None:
        raise ValueError("Could not open image file.")

    # Convert image to grayscale
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray_image = cv2.resize(
        gray_image,
        None,
        fx=2,
        fy=2,
        interpolation=cv2.INTER_CUBIC,
    )

    # Remove noise
    denoised_image = cv2.medianBlur(gray_image, 3)

    # Improve text contrast
    processed_image = cv2.threshold(
        denoised_image,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    )[1]

    # Extract text using Tesseract
    extracted_text = run_tesseract_with_confidence(
        Image.fromarray(processed_image),
        config="--psm 6",
    )

    if not extracted_text:
        raise NoExtractableTextError(
            "No readable text was found in the image. "
            "Please upload a clearer image containing printed text."
        )

    return ReadResult(
        text=extracted_text,
        page_count=1,
        page_texts=[extracted_text],
        page_ocr_used=[True],
    )

def read_pdf_file(path: Path) -> ReadResult:
    reader = PdfReader(str(path))
    rendered_pdf = pymupdf.open(str(path))

    page_texts = []
    page_ocr_used = []

    try:
        for page_number, page in enumerate(reader.pages):
            extracted_text = (page.extract_text() or "").strip()

            if extracted_text:
                page_texts.append(extracted_text)
                page_ocr_used.append(False)
            else:
                ocr_text = extract_text_using_ocr(
                    rendered_pdf[page_number]
                )
                page_texts.append(ocr_text)
                page_ocr_used.append(True)
    finally:
        rendered_pdf.close()

    text = "\n\n".join(
        page_text for page_text in page_texts if page_text
    )

    if not text.strip():
        raise NoExtractableTextError(
            "No extractable text found, even after OCR."
        )

    return ReadResult(
        text=text,
        page_count=len(reader.pages),
        page_texts=page_texts,
        page_ocr_used=page_ocr_used,
    )

def read_document(path: Path) -> ReadResult:
    extension = path.suffix.lower()
    if extension in {".txt", ".md"}:
        return read_text_file(path)
    if extension == ".csv":
        return read_csv_file(path)
    if extension == ".pdf":
        return read_pdf_file(path)
    if extension in {".png", ".jpg", ".jpeg"}:
        return read_image_file(path)
    raise UnsupportedFileError(f"Unsupported file type: {extension or '(no extension)'}")

