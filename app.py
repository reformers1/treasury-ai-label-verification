import streamlit as st
from PIL import Image
import easyocr

st.title("Treasury AI Label Verification")
st.write("Upload a label image and enter application data to verify compliance.")

uploaded_file = st.file_uploader("Upload a label image", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Load and display image
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Label", use_column_width=True)

    # OCR
    st.subheader("Extracted Text (OCR)")
    reader = easyocr.Reader(['en'])
    extracted_text = reader.readtext(image, detail=0)

    st.code("\n".join(extracted_text))
