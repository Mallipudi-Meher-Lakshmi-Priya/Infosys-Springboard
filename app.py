import streamlit as st
import io
import cv2
import numpy as np
from database import authenticate_user, register_user, initialize_database
from filters import process_image_with_filter
if 'users' not in st.session_state:
    initialize_database()
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'page' not in st.session_state:
    st.session_state['page'] = 'login'
def logout():
    """Resets session state to log out the current user."""
    st.session_state['logged_in'] = False
    st.session_state['page'] = 'login'
    st.rerun()

st.set_page_config(page_title="Toonify: AI Image Transformation", layout="wide")
st.title("🎨 Toonify: The Art of Cartooning Images")
if not st.session_state['logged_in']:
    st.sidebar.header("Account Access")

    if st.session_state['page'] == 'login':
        st.subheader("Login to Continue")
        with st.form("login_form"):
            login_user = st.text_input("Username (Hint: root/user)")
            login_pass = st.text_input("Password", type="password")
            login_submit = st.form_submit_button("Login")

            if login_submit:
                if authenticate_user(login_user, login_pass):
                    st.session_state['logged_in'] = True
                    st.session_state['page'] = 'app'
                    st.success("Logged in successfully!")
                    st.rerun()
                else:
                    st.error("Invalid Username or Password.")
        st.write("---")
        if st.button("New User? Register Here"):
            st.session_state['page'] = 'register'
            st.rerun()
            
    elif st.session_state['page'] == 'register':
        st.subheader("Register New Account")
        with st.form("register_form"):
            reg_user = st.text_input("Choose Username")
            reg_pass = st.text_input("Set Password (Min 6 chars)", type="password")
            reg_submit = st.form_submit_button("Register")
            
            if reg_submit:
                if register_user(reg_user, reg_pass):
                    st.success(f"User '{reg_user}' registered successfully! Please log in.")
                    st.session_state['page'] = 'login'
                    st.rerun()

elif st.session_state['logged_in']:
    st.sidebar.button("Logout", on_click=logout)
    st.sidebar.header("Image Transformation")

    uploaded_file = st.sidebar.file_uploader("Upload an Image", type=["jpg", "jpeg", "png"])
    
    selected_filter = st.sidebar.selectbox(
        "Select Filter/Effect",
        ["Classic Cartoon", "Pencil Color Effect", "Sketch Effect", "Anime Simulation", "Watercolor Simulation"]
    )
    
    process_button = st.sidebar.button("Toonify Image")
    if uploaded_file and process_button:
        uploaded_file.seek(0)
        with st.spinner(f"Applying {selected_filter} effect..."):
            try:
                processed_img_rgb = process_image_with_filter(uploaded_file, selected_filter)
                if processed_img_rgb is not None:
                    uploaded_file.seek(0)
                    file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
                    original_img_rgb = cv2.imdecode(file_bytes, 1)
                    original_img_rgb = cv2.cvtColor(original_img_rgb, cv2.COLOR_BGR2RGB)
                    st.subheader("Comparison: Original vs. Processed")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.image(original_img_rgb, caption="Original Image")
                    with col2:
                        st.image(processed_img_rgb, caption=f"Processed: {selected_filter}")
                    st.success("Image successfully processed!")
                    is_success, buffer = cv2.imencode(".jpg", cv2.cvtColor(processed_img_rgb, cv2.COLOR_RGB2BGR))
                    if is_success:
                        st.download_button(
                            label=f"Download Preview ({selected_filter})",
                            data=io.BytesIO(buffer),
                            file_name=f"toonify_preview_{selected_filter.lower().replace(' ', '_')}.jpg",
                            mime="image/jpeg"
                        )
            except Exception as e:
                st.error(f"An error occurred during processing. Please verify your image format.")

    elif uploaded_file:
        st.info("Select a filter and click 'Toonify Image' in the sidebar.")

    elif not uploaded_file:
        st.info("Upload an image from the sidebar to begin.")