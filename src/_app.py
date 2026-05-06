import streamlit as st
from datetime import datetime

# Page Configuration
st.set_page_config(page_title="TTS Test Studio", layout="wide")

# --- Sidebar: Model / System Settings (Optional but recommended) ---
with st.sidebar:
    st.title("System Settings")
    
    default_language = "en-US"
    voice_type = "Neural" 

    selected_lang = st.text_input("Default Language (ISO Code)", value=default_language)
    

# --- Main Area: User Interface ---
st.title("🎙️ PocketTTS App Tester")
st.markdown("Select your options, type some text, and generate speech.")

# Layout Configuration using columns to make it compact
col1, col2 = st.columns(2)

# Column 1: Text Input
with col1:
    st.header("Input Text")
    user_text = st.text_area(
        "Type or paste your text here:",
        height=300,
        placeholder="Hello, how are you today? Please generate audio for this sentence."
    )

# Column 2: Dropdowns (Voices & Languages)
with col2:
    st.header("Audio Configuration")
    
    # Voice Selection
    voice_options = ["Default", "Marcus (Deep)", "Emily (Cheerful)", "Narrator (Male)", "Child"]
    selected_voice = st.selectbox("Select Voice:", options=voice_options)
    
    st.divider()
    
    # Language Selection
    lang_options = [
        ("English (US)", "en-US"), 
        ("Spanish (Spain)", "es-ES"), 
        ("French (France)", "fr-FR"), 
        ("German", "de-DE"), 
        ("Japanese", "ja-JP")
    ]
    # Extract just the labels for the selectbox options, but keep the codes for logic
    language_labels = [lang[0] for lang in lang_options]
    
    selected_language_display = st.selectbox("Select Language:", options=language_labels)
    
    # Map display name back to ISO code for backend usage
    selected_language_code = next((c[1] for c in lang_options if c[0] == selected_language_display), "en-US")

# --- Audio Player & Generation Logic ---
with st.container():
    st.subheader("Result")
    
    # 1. Display the text (Optional: can be hidden if you only want audio)
    st.text(user_text)
    
    # Generate a unique ID for the player based on current session state 
    # This is usually handled by your backend returning an Audio URL or Bytes
    audio_key = f"{selected_voice}_{selected_language_code}"

    # Placeholder logic to simulate audio playback
    # In your real app, you would use: st.audio(your_backend_response, format='audio/wav')
    
    with st.expander("View Generated Audio"):
        col_a, col_b = st.columns([1, 2]) # Use columns inside the expander
        
        with col_a:
            st.warning("🔇 Click Play to generate audio")
            
        with col_b:
            # --- THE PLAY BUTTON AREA ---
            if st.button("⏯️ Play Audio", use_container_width=True):
                # This button logic triggers your backend call
                st.info("▶️ Calling TTS Engine...")
                
                # SIMULATING BACKEND RESPONSE (Remove this block in production)
                # In real life, you replace the 'st.audio' call below with your API response
                
                # Example: 
                # import requests
                # audio_bytes = requests.get(your_api_url).content
                
                st.balloons() # Just a visual effect to show the button works
                
    # The actual audio player. 
    # NOTE: You MUST put the actual audio object here inside the 'if' or as default.
    # Example for a local file or bytes response from backend:
    
    # Placeholder Audio Object (Do not use in production without a valid URL/Bytes)
    # audio_obj = st.audio('sample.wav') 
    
    if st.button("▶️ Generate & Play Sample", type="primary"):
        st.success("Simulating TTS generation...")
        
        # Create a fake audio object using Streamlit's internal mock (if available) 
        # or assume the user has uploaded a file. Here we use a placeholder logic.
        
        # If you have an API returning bytes:
        # if 'audio' in st.session_state:
        #     st.audio(st.session_state['audio'], format='audio/wav')

    # Example of how to display audio once generated from backend:
    # Assuming your backend returns a file URL or BytesIO object named 'audio_file'
    
    if "audio_file" not in st.session_state:
        st.info("Click 'Generate & Play Sample' button above to simulate an API response.")
    else:
        st.markdown(f"**Generated Voice:** {selected_voice}")
        st.markdown(f"**Language:** {selected_language_display}")
        
        # This is where your backend output goes
        audio_bytes = st.session_state["audio_file"] 
        st.audio(
            audio_bytes,
            format="audio/wav",
            start_time=0.0,
            loop=False
        )

