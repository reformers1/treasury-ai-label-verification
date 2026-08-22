import streamlit as st
from PIL import Image
import pytesseract

st.title("Treasury AI Label Verification")

st.write("Upload a label image and enter application data to verify compliance.")

uploaded_file = st.file_uploader("Upload a label image", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Show the image
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Label", use_column_width=True)

    # OCR section
    st.subheader("Extracted Text (OCR)")
    extracted_text = pytesseract.image_to_string(image)
    st.code(extracted_text)
