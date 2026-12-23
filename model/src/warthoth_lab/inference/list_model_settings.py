"""Pinned candidates for the base model comparison."""


def list_model_settings() -> dict[str, dict]:
    """List each candidate with its fixed revision, documented prompts and image limit."""
    return {
        "xiaomi-ocr-0": {
            "repository": "xiaomi-research/Xiaomi-OCR-0",
            "revision": "3ab3084483fcfa81f31d0ec033432e805b1286ac",
            "read_prompt": (
                "Extract all information from the main body of the document image and represent it "
                "in markdown format, ignoring headers and footers. Tables should be expressed in OTSL "
                "format, formulas in the document should be represented using LATEX format, and the "
                "parsing should be organized according to the reading order."),
            "extract_lead": "Extract key information in the image",
            "max_pixels": None,
        },
        "glm-ocr": {
            "repository": "zai-org/GLM-OCR",
            "revision": "2e85a62840ccac27daa451df36c736c4636b8628",
            "read_prompt": "Text Recognition:",
            "extract_lead": "请按下列JSON格式输出图中信息:",
            "max_pixels": None,
        },
        # Reads regions and has no documented JSON extraction, so it only runs the reading task.
        "paddleocr-vl-1.8": {
            "repository": "PaddlePaddle/PaddleOCR-VL-1.8",
            "revision": "7ce6ff8e4aac449e61f6086641912161b09216ae",
            "read_prompt": "OCR:",
            "extract_lead": None,
            "max_pixels": 2048 * 28 * 28,
        },
        # A teacher only: it takes a typed template instead of an example and is based on Qwen3.5-4B.
        "nuextract3": {
            "repository": "numind/NuExtract3",
            "revision": "c99dc8f5641b866aa0192b6ea78f84bf9f3535f1",
            "read_prompt": None,
            "extract_lead": "",
            "max_pixels": 2048 * 32 * 32,
            "is_typed": True,
            # Full precision needs 18 GB and a T4 has 15 GB.
            "dtype": "bfloat16",
        },
    }
