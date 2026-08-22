import streamlit as st
from PIL import Image
import numpy as np
import easyocr
import re
from difflib import SequenceMatcher

st.set_page_config(page_title="Treasury AI Label Verification", layout="wide")

st.title("Treasury AI Label Verification")
st.write(
    "Upload a label image and enter the application data to verify the label "
    "against required TTB fields."
)

# ---------------------------------------------------------------------------
# Required government warning text (must appear, wording is fixed by regulation)
# ---------------------------------------------------------------------------
GOV_WARNING = (
    "GOVERNMENT WARNING: (1) ACCORDING TO THE SURGEON GENERAL, WOMEN SHOULD NOT "
    "DRINK ALCOHOLIC BEVERAGES DURING PREGNANCY BECAUSE OF THE RISK OF BIRTH "
    "DEFECTS. (2) CONSUMPTION OF ALCOHOLIC BEVERAGES IMPAIRS YOUR ABILITY TO "
    "DRIVE A CAR OR OPERATE MACHINERY, AND MAY CAUSE HEALTH PROBLEMS."
)


# ---------------------------------------------------------------------------
# OCR (cached so the model only loads once per session)
# ---------------------------------------------------------------------------
@st.cache_resource
def load_reader():
    return easyocr.Reader(["en"])


def run_ocr(pil_image):
    reader = load_reader()
    results = reader.readtext(np.array(pil_image), detail=0)
    return results


def normalize(text):
    """Lowercase, collapse whitespace, strip punctuation for fuzzy matching."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9%.\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def similarity(a, b):
    return SequenceMatcher(None, normalize(a), normalize(b)).ratio()


# ---------------------------------------------------------------------------
# Field-specific checkers
# ---------------------------------------------------------------------------
def check_text_field(value, full_text_norm, threshold=0.6):
    """Generic fuzzy 'does this value appear somewhere on the label' check."""
    if not value.strip():
        return "SKIPPED", "No application value entered.", None

    value_norm = normalize(value)
    if value_norm in full_text_norm:
        return "PASS", "Exact match found on label.", 1.0

    # sliding window fuzzy match against the joined OCR text
    best_score = 0.0
    words = full_text_norm.split()
    window = max(len(value_norm.split()) + 2, 3)
    for i in range(len(words)):
        chunk = " ".join(words[i : i + window])
        score = similarity(value_norm, chunk)
        best_score = max(best_score, score)

    if best_score >= threshold:
        return "REVIEW", f"Close match found (similarity {best_score:.0%}). Please confirm visually.", best_score
    return "FAIL", f"No sufficient match found on label (best similarity {best_score:.0%}).", best_score


def check_abv(value, full_text_norm):
    if not value.strip():
        return "SKIPPED", "No application ABV entered.", None
    # normalize e.g. "40" -> also try "40%" "40.0%" "40 proof"/etc.
    value = value.strip().replace("%", "")
    patterns = [
        rf"{re.escape(value)}\s*%",
        rf"{re.escape(value)}\.0\s*%",
        rf"alc\.?\s*{re.escape(value)}\s*%",
    ]
    for p in patterns:
        if re.search(p, full_text_norm):
            return "PASS", f"Found alcohol content matching {value}% on label.", 1.0
    return "FAIL", f"Could not find '{value}%' (or close variant) on label.", 0.0


def check_net_contents(value, full_text_norm):
    if not value.strip():
        return "SKIPPED", "No application net contents entered.", None
    value_norm = normalize(value)
    if value_norm in full_text_norm:
        return "PASS", "Exact net contents match found.", 1.0
    # try without units spacing e.g. "750ml" vs "750 ml"
    compact_label = full_text_norm.replace(" ", "")
    compact_value = value_norm.replace(" ", "")
    if compact_value in compact_label:
        return "PASS", "Net contents match found (unit spacing normalized).", 1.0
    return "FAIL", "Net contents not found on label.", 0.0


def check_gov_warning(full_text_norm):
    score = similarity(GOV_WARNING, full_text_norm[: len(normalize(GOV_WARNING)) + 400] or full_text_norm)
    # better: check similarity against best matching window across whole text
    best_score = 0.0
    gw_norm = normalize(GOV_WARNING)
    words = full_text_norm.split()
    window = len(gw_norm.split()) + 10
    for i in range(0, max(len(words) - window, 1) + 1, 5):
        chunk = " ".join(words[i : i + window])
        s = similarity(GOV_WARNING, chunk)
        best_score = max(best_score, s)
    if best_score >= 0.85:
        return "PASS", f"Government warning statement found (similarity {best_score:.0%}).", best_score
    elif best_score >= 0.5:
        return "REVIEW", f"Partial government warning detected (similarity {best_score:.0%}); verify exact wording.", best_score
    return "FAIL", f"Government warning statement not found or does not match required wording (best similarity {best_score:.0%}).", best_score


STATUS_COLOR = {
    "PASS": "🟢",
    "REVIEW": "🟡",
    "FAIL": "🔴",
    "SKIPPED": "⚪",
}

# ---------------------------------------------------------------------------
# UI: Application data entry
# ---------------------------------------------------------------------------
st.subheader("1. Enter Application (COLA) Data")

col1, col2 = st.columns(2)
with col1:
    brand_name = st.text_input("Brand Name")
    class_type = st.text_input("Class / Type Designation", placeholder="e.g., Vodka, Straight Bourbon Whiskey")
    abv = st.text_input("Alcohol Content (% ABV)", placeholder="e.g., 40")
with col2:
    net_contents = st.text_input("Net Contents", placeholder="e.g., 750 mL")
    bottler_info = st.text_input("Name & Address of Bottler/Producer/Importer")
    has_sulfites = st.checkbox("Product contains sulfites (requires 'CONTAINS SULFITES' declaration)")

uploaded_file = st.file_uploader("2. Upload a Label Image", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="Uploaded Label", use_container_width=True)

    st.subheader("3. Extracted Text (OCR)")
    with st.spinner("Running OCR..."):
        extracted_lines = run_ocr(image)
    full_text = "\n".join(extracted_lines)
    st.code(full_text if full_text else "(no text detected)")

    full_text_norm = normalize(full_text)

    st.subheader("4. Compliance Check Results")

    rows = []

    status, detail, score = check_text_field(brand_name, full_text_norm)
    rows.append(("Brand Name", brand_name, status, detail))

    status, detail, score = check_text_field(class_type, full_text_norm)
    rows.append(("Class/Type Designation", class_type, status, detail))

    status, detail, score = check_abv(abv, full_text_norm)
    rows.append(("Alcohol Content (% ABV)", abv, status, detail))

    status, detail, score = check_net_contents(net_contents, full_text_norm)
    rows.append(("Net Contents", net_contents, status, detail))

    status, detail, score = check_text_field(bottler_info, full_text_norm, threshold=0.5)
    rows.append(("Bottler/Producer/Importer Info", bottler_info, status, detail))

    status, detail, score = check_gov_warning(full_text_norm)
    rows.append(("Government Warning Statement", "(required exact wording)", status, detail))

    if has_sulfites:
        status, detail, score = check_text_field("contains sulfites", full_text_norm, threshold=0.7)
        rows.append(("Sulfite Declaration", "CONTAINS SULFITES", status, detail))

    # Summary table
    for field, value, status, detail in rows:
        c1, c2, c3 = st.columns([1, 2, 4])
        with c1:
            st.markdown(f"**{field}**")
        with c2:
            st.markdown(f"{STATUS_COLOR[status]} **{status}**")
        with c3:
            st.markdown(detail)
        st.divider()

    fail_count = sum(1 for r in rows if r[2] == "FAIL")
    review_count = sum(1 for r in rows if r[2] == "REVIEW")

    if fail_count == 0 and review_count == 0:
        st.success("All checked fields passed automated verification.")
    elif fail_count == 0:
        st.warning(f"{review_count} field(s) need manual review. No outright failures.")
    else:
        st.error(f"{fail_count} field(s) failed automated verification. {review_count} field(s) need manual review.")

    st.caption(
        "Note: This is an automated first-pass check based on OCR text matching. "
        "It does not replace manual review by a qualified specialist, and OCR errors "
        "(especially on stylized fonts, low contrast, or curved labels) can produce "
        "false FAIL or REVIEW results — always verify against the physical label."
    )
else:
    st.info("Upload a label image to run OCR and compliance checks.")