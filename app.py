import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Document Agent",
    layout="wide",
)

st.title("Document Agent")
st.write("Manage, upload, and view your documents.")

if "token" not in st.session_state:
    st.session_state.token = None

if st.session_state.token is None:
    st.subheader("Login")

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if not email or not password:
            st.warning("Please enter your email and password.")
        else:
            try:
                response = requests.post(
                    f"{API_URL}/login",
                    json={
                        "email": email,
                        "password": password,
                    },
                    timeout=10,
                )

                if response.status_code == 200:
                    st.session_state.token = response.json()["access_token"]
                    st.success("Login successful.")
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

            except requests.RequestException:
                st.error("Unable to connect to the API. Please try again.")

else:
    st.success("You are logged in.")
    headers = {
        "Authorization": f"Bearer {st.session_state.token}"
    }

    if st.button("Logout"):
        st.session_state.token = None
        st.rerun()

    st.divider()
    st.subheader("My Documents")

    try:
        response = requests.get(
            f"{API_URL}/documents",
            headers=headers,
            timeout=10,
        )

        if response.status_code == 200:
            documents = response.json()

            if documents:
                st.write(f"Total documents: {len(documents)}")

                for document in documents:
                    with st.container(border=True):
                        st.write(f"**{document['original_name']}**")
                        st.write(f"Status: {document['status']}")
                        st.write(f"File type: {document['file_type']}")
                        st.write(f"Size: {document['size_readable']}")
                        st.write(f"Pages: {document['page_count']}")

                        if document["status"] == "failed" and st.button(
                            "Retry Processing",
                            key=f"retry_{document['id']}",
                        ):
                            try:
                                retry_response = requests.post(
                                    f"{API_URL}/documents/{document['id']}/retry",
                                    headers=headers,
                                    timeout=60,
                                )

                                if retry_response.status_code == 200:
                                    st.success("Document processed successfully.")
                                    st.rerun()
                                else:
                                    st.error(
                                        retry_response.json().get(
                                            "detail",
                                            "Document processing failed.",
                                        )
                                    )

                            except requests.RequestException:
                                st.error("Unable to connect to the API.")

                        if st.button("Delete", key=f"delete_{document['id']}"):
                            try:
                                delete_response = requests.delete(
                                    f"{API_URL}/documents/{document['id']}",
                                    headers=headers,
                                    timeout=30,
                                )

                                if delete_response.status_code == 200:
                                    st.success("Document deleted successfully.")
                                    st.rerun()
                                else:
                                    st.error("Unable to delete document.")

                            except requests.RequestException:
                                st.error("Unable to connect to the API.")

                st.divider()
                st.subheader("View Document")

                selected_document = st.selectbox(
                    "Select a document",
                    documents,
                    format_func=lambda document: document["original_name"],
                )

                if st.button("View Document"):
                    try:
                        detail_response = requests.get(
                            f"{API_URL}/documents/{selected_document['id']}",
                            headers=headers,
                            timeout=30,
                        )

                        if detail_response.status_code == 200:
                            document_details = detail_response.json()

                            st.write("Document Preview")
                            st.text_area(
                                "Extracted preview",
                                value=document_details["preview"],
                                height=200,
                                disabled=True,
                            )
                            st.divider()
                            st.subheader("Extracted Page Text")

                            try:
                                pages_response = requests.get(
                                    f"{API_URL}/documents/{selected_document['id']}/pages",
                                    headers=headers,
                                    timeout=30,
                                )

                                if pages_response.status_code == 200:
                                    pages = pages_response.json()

                                    if pages:
                                        for page in pages:
                                            st.write(f"Page {page['page_number']}")

                                            if page["ocr_used"]:
                                                st.write("Extraction method: OCR")
                                            else:
                                                st.write("Extraction method: Direct text extraction")

                                            st.text_area(
                                                f"Page {page['page_number']} text",
                                                value=page["extracted_text"],
                                                height=250,
                                                disabled=True,
                                                key=f"page_{selected_document['id']}_{page['page_number']}",
                                            )
                                    else:
                                        st.info("No extracted page text is available.")

                                else:
                                    st.error("Unable to retrieve extracted page text.")

                            except requests.RequestException:
                                st.error("Unable to connect to the API.")
                        else:
                            st.error("Unable to retrieve document preview.")

                    except requests.RequestException:
                        st.error("Unable to connect to the API.")

            else:
                st.info("You haven't uploaded any documents yet.")

        else:
            st.error("Unable to retrieve documents.")

    except requests.RequestException:
        st.error("Unable to connect to the API.")

    st.divider()
    st.subheader("Upload Document")

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["txt", "md", "csv", "pdf", "png", "jpg", "jpeg"],
    )

    if st.button("Upload Document"):
        if uploaded_file is None:
            st.warning("Please select a document first.")
        else:
            try:
                response = requests.post(
                    f"{API_URL}/documents",
                    headers=headers,
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type,
                        )
                    },
                    timeout=60,
                )

                if response.status_code == 200:
                    st.success("Document uploaded successfully.")
                    st.rerun()

                elif response.status_code == 409:
                    st.warning("This document has already been uploaded.")

                else:
                    error_detail = response.json().get(
                        "detail",
                        "Document upload failed.",
                    )

                    if isinstance(error_detail, dict):
                        st.error(error_detail.get("message", "Document processing failed."))

                        for error_message in error_detail.get("errors", []):
                            st.warning(error_message)
                    else:
                        st.error(error_detail)

            except requests.RequestException:
                st.error("Unable to connect to the API.")


