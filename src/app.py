from __init__ import logger 
from config import CFG
import streamlit as st
import requests
from datetime import datetime
import os.path as osp
import re
from urllib.parse import urljoin 

st.set_page_config(page_title="Pocket TTS Studio", layout="wide")

# Initialize session state for audio URL
if 'audio_url' not in st.session_state:
    st.session_state['audio_url'] = None

# --- UI Layout ---
st.title("🎙️ Pocket TTS Studio")
st.markdown("Generates audio and saves it to `data/outputs` in the container.")

col1, col2 = st.columns(2)

with col1:
    st.header("Input Text")
    user_text = st.text_area("Type your text:", height=300, placeholder="Hello world!")

with col2:
    st.header("Voice Settings")
        
    lang_options = [
        "english (US)", 
        "french_24l",
        "spanish",
        "german", 
        "portuguese",  # pt-BR is standard for Brazilian Portuguese, pt-PT for European
        "italian",
    ]

    voice_map = {
        "english (US)": ["alba",
                        "anna",
                        "azelma",
                        "bill_boerst",
                        "caro_davy",
                        "charles",
                        "cosette",
                        "eponine",
                        "eve",
                        "fantine",
                        "george",
                        "jane",
                        "jean",
                        "javert",
                        "marius",
                        "mary",
                        "michael",
                        "paul",
                        "peter_yearsley",
                        "stuart_bell",
                        "vera"],
        "french_24l": ["estelle"],
        "spanish": ["lola"],
        "german": ["juergen"], 
        "portuguese": ["rafael"],
        "italian": ["giovanni"],

    }

    selected_lang = st.selectbox("Language:", options=lang_options, index=lang_options.index(CFG.DEFAULT_LANG))
    selected_voice = st.selectbox("Select Voice:", options=voice_map[selected_lang])

# --- Generation Logic ---
# col_gen1 = st.columns(1)

generate_btn = st.button("🔊 Generate audio", use_container_width=True)

# with col_gen2:
#     # A button to just play if one exists
#     if st.session_state.get('audio_url'):
#         play_btn = st.button("▶️ Play Existing Audio", use_container_width=True)

# --- Execution Logic ---
if generate_btn:
    if not user_text:
        st.error("Please enter text first.")
    else:
        with st.spinner("Synthesizing and saving audio..."):
            try:
                payload = {
                    "text": user_text,
                    "voice_name": selected_voice,
                }
                
                # Call Backend Generation Endpoint
                response = requests.post(
                    f"{CFG.BASE_URL}/generate-audio", 
                    json=payload
                )
                
                if response.status_code == 200:
                    audio_bytes = response.content
                    
                    # Extract the filename from the 'Content-Disposition' header
                    content_disposition = response.headers.get("Content-Disposition")
                    filename = "output.wav" # Fallback
                    
                    if content_disposition:
                        match = re.search(r'filename=["\']?([^"\';]+)["\']?', content_disposition)

                        if match:
                            filename = match.group(1)                        
                    
                    # Construct the URL to serve the static file
                    audio_url = osp.join(CFG.OUTPUT_DIR_URL, filename)

                    st.session_state['audio_url'] = audio_url
                    st.success(f"✅ Audio saved! Filename: {filename}")
                    
                else:
                    st.error(f"Generation Failed (HTTP {response.status_code}): {response.text}")
                    
            except Exception as e:
                st.error(f"Network Error: {str(e)}")

# --- Audio Player ---
if st.session_state.get('audio_url'):
    st.subheader("Result")
    
    # Display the file URL info
    # st.info(f"**Generated File**: `{st.session_state['audio_url']}`")
    # st.info(f"**Saved Location**: `data/outputs/{osp.basename(st.session_state['audio_url'])}`")
    
    st.audio(
        st.session_state['audio_url'], 
        format="audio/wav",
        autoplay=True
    )
else:
    st.info("Waiting for generation... Click 'Generate & Save to Disk' button.")
