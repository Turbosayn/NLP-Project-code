# app.py
import streamlit as st
import os
import tempfile
from main import run_commentary_pipeline
from gtts import gTTS

# --- UI Configuration ---
st.set_page_config(page_title="SoccerCommentator AI", layout="wide")
st.title("⚽ SoccerCommentator AI ⚽")
st.write("Upload a soccer clip, tell me the player's name, and get real-time, AI-powered audio commentary!")

# --- Main Layout ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Upload Your Clip")
    uploaded_file = st.file_uploader("Choose a video file...", type=["mp4", "mkv", "avi"])
    selected_player = st.text_input(
        "Who is the main player in this clip?",
        placeholder="e.g., Lionel Messi"
    )    
    if uploaded_file is not None:
        st.video(uploaded_file)

with col2:
    st.subheader("Generated Commentary")
    
    # We add a check to make sure the user has entered a player name
    if uploaded_file is not None and selected_player and st.button("Generate Commentary"):
        # We add another check to ensure the name is reasonably long (not just "L")
        if len(selected_player.split()) < 2:
            st.warning("Please enter the player's full name for the best results (e.g., 'Cristiano Ronaldo').")
        else:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmpfile:
                tmpfile.write(uploaded_file.getvalue())
                video_path = tmpfile.name
            
            with st.spinner('🎙️ Analyzing the clip and warming up the mic...'):
                try:
                    # Run the pipeline with the user-provided player name
                    final_commentary = run_commentary_pipeline(video_path, player_name=selected_player)
                    
                    if "DECODING_ERROR" in final_commentary:
                         st.error(
                            """
                            **Video Processing Failed!**
                            This can happen if the video is in an unsupported format.
                            Please try converting it to **MP4 (H.264 codec)** using an online tool.
                            """
                        )
                    else:
                        tts = gTTS(text=final_commentary, lang='en', slow=False)
                        tts_path = os.path.join(tempfile.gettempdir(), "commentary.mp3")
                        tts.save(tts_path)
                                                
                        st.success("Commentary Generated!")
                        st.markdown(f"**Commentary:** *'{final_commentary}'*")
                        
                        # Display the audio player
                        st.audio(tts_path)
                        
                        # Clean up the audio file
                        os.remove(tts_path)

                except Exception as e:
                    st.error(f"An error occurred: {e}")
            
            # Clean up the temporary video file
            os.remove(video_path)