
import cv2
import pytesseract

from pytesseract import Output


pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def calculate_confidence(image, config):

    data = pytesseract.image_to_data(
        image,
        config=config,
        output_type=Output.DICT
    )

    scores = []
    valid_words = []

    for word, confidence in zip(data["text"], data["conf"]):

        word = word.strip()

        try:
            score = float(confidence)

            if score >= 0 and word:
                scores.append(score)
                valid_words.append(word)

        except (ValueError, TypeError):
            continue

    if not scores:
        return "", 0

    average_confidence = sum(scores) / len(scores)

    # Reward candidates that recognise more words.
    word_bonus = min(len(valid_words), 60) * 0.4

    # Penalise candidates containing very little readable text.
    if len(valid_words) < 3:
        word_bonus -= 10

    final_score = average_confidence + word_bonus

    # Reconstruct text using Tesseract's line information.
    text = pytesseract.image_to_string(
        image,
        config=config
    ).strip()

    return text, final_score


def extract_text(image_path):

    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError("Unable to read the uploaded image.")

    # 1. Convert to grayscale.
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # 2. Enlarge the image.
    enlarged = cv2.resize(
        gray,
        None,
        fx=3,
        fy=3,
        interpolation=cv2.INTER_CUBIC
    )

    # 3. Reduce image noise.
    denoised = cv2.bilateralFilter(
        enlarged,
        9,
        75,
        75
    )

    # 4. Improve local contrast.
    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(denoised)

    # 5. Sharpen the text.
    blurred = cv2.GaussianBlur(
        enhanced,
        (0, 0),
        2
    )

    sharpened = cv2.addWeighted(
        enhanced,
        1.5,
        blurred,
        -0.5,
        0
    )

    # 6. Otsu thresholding.
    _, otsu = cv2.threshold(
        enhanced,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # 7. Adaptive thresholding.
    adaptive = cv2.adaptiveThreshold(
        enhanced,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11
    )

    # 8. Inverted thresholding.
    inverted = cv2.bitwise_not(otsu)

    processed_images = [
        enlarged,
        denoised,
        enhanced,
        sharpened,
        otsu,
        adaptive,
        inverted
    ]

    # Test different page segmentation modes.
    psm_modes = [3, 4, 6, 11]

    candidates = []

    for processed_image in processed_images:

        for psm in psm_modes:

            config = f"--oem 3 --psm {psm}"

            text, score = calculate_confidence(
                processed_image,
                config
            )

            if text.strip():
                candidates.append((text, score))

    if not candidates:
        return ""

    # Select the candidate with the highest combined score.
    best_result = max(
        candidates,
        key=lambda item: item[1]
    )

    return best_result[0]
