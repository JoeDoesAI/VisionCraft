import base64
import io
import os
from datetime import datetime

import streamlit as st
from PIL import Image
from google import genai
from google.genai import types

# ----------------------------------------------------------------------------
# Page config
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="VisionCraft",
    layout="centered",
)

MODEL_ID = "gemini-2.5-flash-image"  # "Nano Banana" — current Gemini image model

# ----------------------------------------------------------------------------
# Sidebar: API key + settings
# ----------------------------------------------------------------------------
st.sidebar.title("⚙️ Settings")

api_key = st.sidebar.text_input(
    "Gemini API Key",
    value=os.environ.get("GEMINI_API_KEY", ""),
    type="password",
    help="Get a key from https://aistudio.google.com/apikey. "
         "You can also set it via the GEMINI_API_KEY env var or in .streamlit/secrets.toml",
)

# Fall back to Streamlit secrets if nothing typed/env-set
if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass

aspect_ratio = st.sidebar.selectbox(
    "Aspect ratio",
    ["1:1", "16:9", "9:16", "4:3", "3:4"],
    index=0,
)

num_images = st.sidebar.slider("Number of images", 1, 4, 1)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Uses Google's Gemini `gemini-2.5-flash-image` model. "
    "Google's older dedicated Imagen models are being retired "
    "(shutting down Aug 17, 2026), so this app uses the current "
    "recommended image model instead."
)


st.title("VisonCraft")
st.write("Describe what you want to see, and let Gemini generate it.")

if "history" not in st.session_state:
    st.session_state.history = []  # list of dicts: {prompt, images: [bytes], time}

prompt = st.text_area(
    "Prompt",
    placeholder="A cozy reading nook by a rainy window, warm lamp light, watercolor style",
    height=100,
)

generate_clicked = st.button("✨ Generate", type="primary", use_container_width=True)

# ----------------------------------------------------------------------------
# Generation logic
# ----------------------------------------------------------------------------
def generate_images(client: genai.Client, prompt: str, n: int, ratio: str):
    """Call Gemini and return a list of PIL Images."""
    images = []
    for _ in range(n):
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
                image_config=types.ImageConfig(aspect_ratio=ratio),
            ),
        )
        for part in response.parts:
            if part.inline_data:
                img = Image.open(io.BytesIO(part.inline_data.data))
                images.append(img)
    return images


if generate_clicked:
    if not api_key:
        st.error("Please enter your Gemini API key in the sidebar.")
    elif not prompt.strip():
        st.warning("Please enter a prompt describing the image you want.")
    else:
        try:
            client = genai.Client(api_key=api_key)
            with st.spinner(f"Generating {num_images} image(s)..."):
                images = generate_images(client, prompt, num_images, aspect_ratio)

            if not images:
                st.error(
                    "No image was returned. The prompt may have been blocked by "
                    "safety filters, or the API returned an unexpected response."
                )
            else:
                st.session_state.history.insert(
                    0,
                    {
                        "prompt": prompt,
                        "images": images,
                        "time": datetime.now().strftime("%H:%M:%S"),
                    },
                )
        except Exception as e:
            st.error(f"Generation failed: {e}")

# ----------------------------------------------------------------------------
# Display results
# ----------------------------------------------------------------------------
if st.session_state.history:
    st.markdown("---")
    for i, entry in enumerate(st.session_state.history):
        st.subheader(f'"{entry["prompt"]}"')
        st.caption(f"Generated at {entry['time']}")
        cols = st.columns(len(entry["images"]))
        for j, (col, img) in enumerate(zip(cols, entry["images"])):
            with col:
                st.image(img, use_container_width=True)
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                st.download_button(
                    "⬇️ Download",
                    data=buf.getvalue(),
                    file_name=f"generated_{i}_{j}.png",
                    mime="image/png",
                    key=f"dl_{i}_{j}",
                    use_container_width=True,
                )
        st.markdown("---")

    if st.button("🗑️ Clear history"):
        st.session_state.history = []
        st.rerun()
else:
    st.info("Your generated images will appear here.")