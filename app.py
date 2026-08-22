import streamlit as st

st.title("Treasury AI Label Verification")

st.write("Upload a label image and enter application data to verify compliance.")

# --- Upload Section ---
uploaded_file = st.file_uploader(
    "Upload a label image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    st.image(uploaded_file, caption="Uploaded Label", use_column_width=True)
    st.success("Image uploaded successfully!")

    st.subheader("Application Data")

    # --- Application Data Form ---
    with st.form("application_form"):
        brand_name = st.text_input("Brand Name")
        class_type = st.text_input("Class/Type")
        alcohol_content = st.text_input("Alcohol Content (ABV)")
        net_contents = st.text_input("Net Contents")
        gov_warning = st.text_area("Government Warning Text")

        submitted = st.form_submit_button("Verify Label")

    if submitted:
        st.subheader("Verification Results")

        # --- Placeholder for OCR + Matching Logic ---
        # Replace these with your actual logic later
        extracted_text = "PLACEHOLDER: OCR output goes here"
        st.write("### Extracted Text from Label")
        st.code(extracted_text)

        # Example comparison output structure
        results = {
            "Brand Name": {"application": brand_name, "label": "PLACEHOLDER", "match": False},
            "Class/Type": {"application": class_type, "label": "PLACEHOLDER", "match": False},
            "Alcohol Content": {"application": alcohol_content, "label": "PLACEHOLDER", "match": False},
            "Net Contents": {"application": net_contents, "label": "PLACEHOLDER", "match": False},
            "Government Warning": {"application": gov_warning, "label": "PLACEHOLDER", "match": False},
        }

        # Display results cleanly
        for field, info in results.items():
            st.write(f"### {field}")
            st.write(f"- Application: **{info['application']}**")
            st.write(f"- Label: **{info['label']}**")
            st.write(f"- Match: {'✅ Yes' if info['match'] else '❌ No'}")
            st.write("---")
