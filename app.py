import streamlit as st

st.title("Treasury AI Label Verification")

st.write("Upload a label image to begin verification.")

# File upload component
uploaded_file = st.file_uploader(
    "Upload a label image",
    type=["jpg", "jpeg", "png"]
)

# Display the uploaded image
if uploaded_file is not None:
    st.image(uploaded_file, caption="Uploaded Label", use_column_width=True)
    st.success("Image uploaded successfully!")
