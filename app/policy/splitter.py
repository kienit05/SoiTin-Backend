import re

# Một số viết tắt tiếng Việt phổ biến tránh tách nhầm câu.
_ABBREVIATIONS = {
    "tp",
    "ts",
    "pgs",
    "gs",
    "ths",
    "bs",
    "ks",
    "mr",
    "mrs",
    "ms",
    "dr",
    "st",
    "v.v",
}

_WHITESPACE_RE = re.compile(r"\s+")
_TERMINATOR_RE = re.compile(r"([.!?…]+)(?=\s|$)")


def _ends_with_abbreviation(text: str) -> bool:
    lowered = text.rstrip().lower()
    if lowered.endswith("."):
        token = lowered[:-1].rsplit(" ", 1)[-1]
        if token in _ABBREVIATIONS:
            return True
    return False


def split_sentences(text: str) -> list[str]:
    """Tách đoạn văn tiếng Việt thành danh sách câu một cách xác định.

    Giữ nguyên số thập phân (ví dụ 3.14), ngày/mã dạng chấm liền nhau và một số viết tắt.
    """
    cleaned = _WHITESPACE_RE.sub(" ", text).strip()
    if not cleaned:
        return []

    sentences: list[str] = []
    start = 0

    for match in _TERMINATOR_RE.finditer(cleaned):
        end = match.end()
        punct = match.group(1)

        # Không tách dấu chấm nằm giữa viết tắt phổ biến (ví dụ "TS. Nguyễn Văn A").
        candidate = cleaned[start:end].strip()
        if punct == "." and _ends_with_abbreviation(candidate):
            continue

        # Không tách "TP. HCM" nếu ký tự ngay trước là chữ viết hoa đơn lẻ hoặc số.
        if punct == "." and len(candidate) >= 2 and candidate[-2].isdigit():
            after = cleaned[end:].lstrip()
            if after and after[0].isdigit():
                continue

        if candidate:
            sentences.append(candidate)
        start = end

    remainder = cleaned[start:].strip()
    if remainder:
        sentences.append(remainder)

    return sentences
