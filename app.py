"""
The Multi-Modal Visual Novel
An AI-powered "Choose Your Own Adventure" Visual Novel using Gemini API,
Pollinations Image API, and gTTS for voice narration.

Author: Antigravity AI
OS: Windows
"""

import os
import re
import json
import tempfile
import urllib.parse
from io import BytesIO
from typing import Dict, List, Any, Optional

import requests
import streamlit as st
import google.generativeai as genai
from PIL import Image
from gtts import gTTS
import edge_tts
import asyncio

# =====================================================================
# 1. PAGE CONFIGURATION & STYLING
# =====================================================================

st.set_page_config(
    page_title="The Multi-Modal Visual Novel",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Cyberpunk & Glassmorphism Stylesheet
CUSTOM_CSS = """
<style>
/* Hide Default Streamlit Style Elements */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Custom Font Import */
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@500;600;700&family=Share+Tech+Mono&display=swap');

/* Base Body Styles */
body, .stApp {
    background-color: #060214 !important;
    background-image: 
        radial-gradient(circle at 15% 20%, rgba(93, 12, 233, 0.15) 0%, transparent 45%),
        radial-gradient(circle at 85% 80%, rgba(0, 240, 255, 0.12) 0%, transparent 45%),
        linear-gradient(180deg, #05020c, #0d061e) !important;
    background-attachment: fixed !important;
    color: #e0d9f6 !important;
    font-family: 'Rajdhani', 'Roboto', sans-serif !important;
}

/* Sidebar Custom Styling */
section[data-testid="stSidebar"] {
    background: rgba(10, 5, 25, 0.92) !important;
    border-right: 1px solid rgba(138, 43, 226, 0.25) !important;
    backdrop-filter: blur(12px) !important;
}

section[data-testid="stSidebar"] .stMarkdown h1, 
section[data-testid="stSidebar"] .stMarkdown h2, 
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #00f0ff !important;
    text-shadow: 0 0 10px rgba(0, 240, 255, 0.4) !important;
    font-family: 'Orbitron', sans-serif !important;
}

/* Glassmorphism Title Panel */
.cyber-title-card {
    background: rgba(18, 10, 36, 0.65);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(138, 43, 226, 0.35);
    border-top: 3px solid #00f0ff;
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 25px;
    text-align: center;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.6), 0 0 20px rgba(0, 240, 255, 0.1);
}

.cyber-subtitle {
    font-family: 'Share Tech Mono', monospace !important;
    color: #00f0ff !important;
    font-size: 0.95rem !important;
    letter-spacing: 4px !important;
    text-transform: uppercase !important;
    margin-top: 6px !important;
}

/* Glassmorphism Story Card */
.glass-card {
    background: rgba(22, 11, 46, 0.55) !important;
    backdrop-filter: blur(14px) !important;
    -webkit-backdrop-filter: blur(14px) !important;
    border: 1px solid rgba(138, 43, 226, 0.25) !important;
    border-left: 5px solid #00f0ff !important;
    border-radius: 12px !important;
    padding: 25px !important;
    box-shadow: 0 10px 40px 0 rgba(0, 0, 0, 0.55) !important;
    margin-bottom: 24px !important;
    transition: all 0.3s cubic-bezier(0.165, 0.84, 0.44, 1) !important;
}

.glass-card:hover {
    border-color: rgba(0, 240, 255, 0.45) !important;
    box-shadow: 0 10px 40px 0 rgba(0, 240, 255, 0.15) !important;
}

.cyber-badge {
    background: linear-gradient(90deg, #8a2be2 0%, #00f0ff 100%) !important;
    color: #ffffff !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.85rem !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 2px !important;
    padding: 4px 12px !important;
    border-radius: 4px !important;
    display: inline-block !important;
    margin-bottom: 15px !important;
    box-shadow: 0 0 12px rgba(0, 240, 255, 0.35) !important;
}

.story-header {
    font-family: 'Orbitron', sans-serif !important;
    font-size: 1.5rem !important;
    font-weight: 700 !important;
    color: #00f0ff !important;
    text-shadow: 0 0 10px rgba(0, 240, 255, 0.45) !important;
    margin-bottom: 15px !important;
}

.story-content {
    font-size: 1.15rem !important;
    line-height: 1.7 !important;
    color: #e2daf7 !important;
    text-align: justify !important;
    margin-bottom: 12px !important;
}

/* Image Card glowing border */
div[data-testid="stImage"] img {
    border-radius: 12px !important;
    border: 2px solid rgba(138, 43, 226, 0.45) !important;
    box-shadow: 0 0 25px rgba(138, 43, 226, 0.35) !important;
    transition: all 0.3s cubic-bezier(0.165, 0.84, 0.44, 1) !important;
}

div[data-testid="stImage"] img:hover {
    border-color: #00f0ff !important;
    box-shadow: 0 0 35px rgba(0, 240, 255, 0.45) !important;
    transform: scale(1.015) !important;
}

/* Styled Streamlit Main Action Choice Buttons */
div.stButton > button {
    background: linear-gradient(135deg, rgba(16, 5, 36, 0.85) 0%, rgba(35, 10, 80, 0.85) 100%) !important;
    color: #00f0ff !important;
    border: 1px solid #00f0ff !important;
    border-radius: 8px !important;
    padding: 14px 20px !important;
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 1.1rem !important;
    font-weight: 600 !important;
    transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.35), 0 0 12px rgba(0, 240, 255, 0.15) !important;
    cursor: pointer !important;
    text-shadow: 0 0 5px rgba(0, 240, 255, 0.5) !important;
    width: 100% !important;
    white-space: normal !important;
    word-wrap: break-word !important;
    text-align: left !important;
}

div.stButton > button:hover {
    background: linear-gradient(135deg, #00f0ff 0%, #00bfff 100%) !important;
    color: #080313 !important;
    border-color: #00f0ff !important;
    box-shadow: 0 0 25px rgba(0, 240, 255, 0.70) !important;
    transform: translateY(-3px) !important;
    text-shadow: none !important;
}

div.stButton > button:active {
    transform: translateY(1px) !important;
}

/* Sidebar Utility Buttons (Restart, Clear, etc) and general sidebar controls */
section[data-testid="stSidebar"] div.stButton > button {
    background: rgba(138, 43, 226, 0.12) !important;
    color: #bfa0ff !important;
    border: 1px solid #8a2be2 !important;
    box-shadow: none !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.95rem !important;
    text-align: center !important;
    padding: 8px 12px !important;
}

section[data-testid="stSidebar"] div.stButton > button:hover {
    background: #8a2be2 !important;
    color: #ffffff !important;
    box-shadow: 0 0 15px rgba(138, 43, 226, 0.6) !important;
    border-color: #8a2be2 !important;
    transform: none !important;
}

/* Terminal Log Box */
.terminal-card {
    background: rgba(10, 5, 20, 0.85) !important;
    border: 1px solid rgba(0, 240, 255, 0.2) !important;
    border-radius: 8px !important;
    font-family: 'Share Tech Mono', monospace !important;
    padding: 16px !important;
    color: #39ff14 !important; /* Cyber Green */
    box-shadow: 0 0 12px rgba(0, 255, 0, 0.06) !important;
    max-height: 200px !important;
    overflow-y: auto !important;
    margin-bottom: 24px !important;
}

.terminal-header {
    color: #ff007f !important; /* Cyber Pink */
    font-weight: bold !important;
    border-bottom: 1px dashed rgba(255, 0, 127, 0.3) !important;
    padding-bottom: 6px !important;
    margin-bottom: 10px !important;
    display: flex !important;
    justify-content: space-between !important;
}

/* Form inputs styling override */
.stTextInput input, .stSelectbox select {
    background-color: rgba(22, 11, 46, 0.65) !important;
    border: 1px solid rgba(138, 43, 226, 0.35) !important;
    color: #ffffff !important;
    border-radius: 6px !important;
}

/* Animations */
@keyframes pulse {
    0% { text-shadow: 0 0 10px rgba(0, 240, 255, 0.4); }
    50% { text-shadow: 0 0 20px rgba(0, 240, 255, 0.8), 0 0 30px rgba(0, 240, 255, 0.4); }
    100% { text-shadow: 0 0 10px rgba(0, 240, 255, 0.4); }
}

@keyframes slideIn {
    from { opacity: 0; transform: translateY(22px); }
    to { opacity: 1; transform: translateY(0); }
}

.animated-header {
    animation: pulse 3s infinite ease-in-out !important;
    font-size: 2.8rem !important;
    font-weight: 800 !important;
    background: linear-gradient(90deg, #00f0ff, #8a2be2) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
    text-align: center !important;
    margin-bottom: 5px !important;
    letter-spacing: 2px !important;
}

.story-panel {
    animation: slideIn 0.7s cubic-bezier(0.16, 1, 0.3, 1) !important;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# =====================================================================
# 2. SESSION STATE MANAGEMENT & INITIALIZATION (PHASE 2)
# =====================================================================

def init_session_state() -> None:
    """Initialize session state variables if they do not yet exist."""
    if "initialized" not in st.session_state:
        st.session_state.initialized = True
        st.session_state.chat = None               # Holds Gemini chat object
        st.session_state.current_story = None      # dict with keys: story_text, image_prompt, options
        st.session_state.current_image = None      # Cached raw bytes or PIL Image object
        st.session_state.current_audio = None      # File path to generated gTTS mp3
        st.session_state.error_message = None      # Keeps track of terminal API failure strings
        st.session_state.history = []              # Narrative logs / past history summary
        st.session_state.player_progress = {
            "chapter": 1,
            "choices_made": []
        }

init_session_state()


# =====================================================================
# 3. CORE HELPER FUNCTIONS & API INTEGRATION (PHASE 13)
# =====================================================================

@st.cache_resource
def get_gemini_client(api_key: str) -> Optional[Any]:
    """Configure Gemini client globally and return module reference."""
    if not api_key:
        return None
    try:
        genai.configure(api_key=api_key)
        return genai
    except Exception as e:
        st.error(f"Error configuring Google Gemini: {str(e)}")
        return None


def parse_json(raw_text: str) -> Dict[str, Any]:
    """
    Parse JSON payload from Gemini response text.
    Handles potential markdown wraps, backticks, or outer garbage content.
    """
    text_clean = raw_text.strip()
    
    # Strip markdown block ticks if present
    if text_clean.startswith("```"):
        match = re.search(r"```(?:json)?\s*(.*?)\s*```", text_clean, re.DOTALL)
        if match:
            text_clean = match.group(1).strip()
            
    try:
        return json.loads(text_clean)
    except json.JSONDecodeError:
        pass
        
    # Attempt to locate first { and last } to grab the raw JSON
    match = re.search(r"(\{.*\})", text_clean, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
            
    raise ValueError("System was unable to isolate valid JSON format from raw transmission.")


def generate_story(chat: Any, prompt_text: str) -> str:
    """Send text prompt to Gemini chat object and return narrative string."""
    try:
        response = chat.send_message(prompt_text)
        return response.text
    except Exception as e:
        raise Exception(f"Gemini API invocation failed: {str(e)}")


def generate_image(prompt: str) -> Optional[Image.Image]:
    """
    Generate and download image bytes from Pollinations API for a given prompt.
    Returns PIL Image or raises Exception.
    """
    try:
        encoded_prompt = urllib.parse.quote(prompt)
        # Using Pollinations.ai simple API structure with model & dimension overrides
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=800&height=600&nologo=true&private=true"
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=25)
        
        if response.status_code == 200:
            # Check if bytes are actual image readable by PIL
            img = Image.open(BytesIO(response.content))
            return img
        else:
            raise Exception(f"HTTP Return Code {response.status_code}")
    except Exception as e:
        raise Exception(f"Pollinations network transaction error: {str(e)}")


def generate_audio(story_text: str) -> Optional[str]:
    """
    Convert text to speech narration stream using gTTS.
    Cleans up old temp files, saves mp3 and returns the temp path.
    """
    # 1. Clean up old narration file if exists to prevent file locking issues
    if st.session_state.current_audio and os.path.exists(st.session_state.current_audio):
        try:
            os.remove(st.session_state.current_audio)
        except Exception:
            pass
            
    try:
        # Create TTS
        tts = gTTS(text=story_text, lang='en', tld='com')
        # Create unique temp record
        fd, path = tempfile.mkstemp(suffix='.mp3')
        os.close(fd) # Close file descriptor so gTTS can write inside OS
        tts.save(path)
        return path
    except Exception as e:
        raise Exception(f"gTTS audio synthesis failure: {str(e)}")


def reset_story() -> None:
    """Wipe current state logs, progress trackers, and API chat context."""
    # Attempt to clean up physical sound file before resetting path
    if st.session_state.current_audio and os.path.exists(st.session_state.current_audio):
        try:
            os.remove(st.session_state.current_audio)
        except Exception:
            pass
            
    st.session_state.chat = None
    st.session_state.current_story = None
    st.session_state.current_image = None
    st.session_state.current_audio = None
    st.session_state.error_message = None
    st.session_state.history = []
    st.session_state.player_progress = {
        "chapter": 1,
        "choices_made": []
    }


# =====================================================================
# 4. GAME SYSTEM LOADER (STATE UPDATERS)
# =====================================================================

def start_adventure(genre: str, art_style: str, api_key: str) -> None:
    """Initialize a brand-new game. Set instructions, start chat, generate introduction."""
    reset_story()
    
    # 1. Setup client configuration
    client_genai = get_gemini_client(api_key)
    if not client_genai:
        st.session_state.error_message = "Failed to connect to Google Gemini API. Please check your token."
        return
        

    # System Prompt
    try:
        system_instruction = (
        "You are an award-winning interactive story writer and game narrator. "
        "Your job is to create a highly immersive, emotional, cinematic, and suspenseful "
        "Choose Your Own Adventure experience.\n\n"

        f"The story genre is '{genre}' and the visual style is '{art_style}'.\n\n"

        "=========================\n"
        "LANGUAGE RULES\n"
        "=========================\n"
        "- ALWAYS write the story in natural Hinglish (Hindi written in English letters).\n"
        "- Never write the story in pure English.\n"
        "- Use simple, everyday language that an Indian audience naturally speaks.\n"
        "- Mix Hindi and English naturally.\n"
        "- Make dialogues realistic and emotional.\n"
        "- Avoid robotic or bookish language.\n\n"

        "Example:\n"
        "\"Tum dheere dheere jungle ke andar badhte ho. Hawa me ajeeb si thandak hai aur charo taraf sannata chhaya hua hai. "
        "Achanak tumhare saamne ek purana mahal nazar aata hai jiske andar se neeli roshni aa rahi hai. "
        "Dil ki dhadkan tez ho jati hai. Lagta hai andar koi bahut bada raaz chhupa hua hai.\"\n\n"

        "=========================\n"
        "STORY RULES\n"
        "=========================\n"
        "- Every story segment must be between 100 and 150 words.\n"
        "- Every scene should feel like a movie.\n"
        "- Add suspense, mystery, emotions and adventure.\n"
        "- Every player choice should have meaningful consequences.\n"
        "- Never repeat the same situation or options.\n"
        "- End every scene with a cliffhanger.\n"
        "- Keep the player curious to continue.\n\n"

        "=========================\n"
        "CHOICES\n"
        "=========================\n"
        "- Generate EXACTLY 3 choices.\n"
        "- Write choices in Hinglish.\n"
        "- Keep each choice short and exciting.\n"
        "- Example:\n"
        "1. Mahal ke andar jao\n"
        "2. Jungle ki dusri taraf explore karo\n"
        "3. Wapas gaon laut jao\n\n"

        "=========================\n"
        "IMAGE PROMPT\n"
        "=========================\n"
        "- image_prompt MUST always be in English.\n"
        "- Make it detailed for AI image generation.\n"
        f"- Mention the '{art_style}' style.\n\n"

        "=========================\n"
        "OUTPUT FORMAT\n"
        "=========================\n"

        "{\n"
        '    "story_text": "...",\n'
        '    "image_prompt": "...",\n'
        '    "options": [\n'
        '        "Option 1",\n'
        '        "Option 2",\n'
        '        "Option 3"\n'
        "    ]\n"
        "}\n\n"

        "Return ONLY the JSON object."
        "Do not use markdown."
        "Do not add explanations."
        "Do not write anything outside the JSON."
    )
        
        # Instantiate Model
        model = client_genai.GenerativeModel(
            model_name="gemini-3.5-flash",
            generation_config={"response_mime_type": "application/json"},
            system_instruction=system_instruction
        )
        
        # Create Chat session
        chat = model.start_chat(history=[])
        st.session_state.chat = chat
        
        # 2. Trigger first prompt (Introduction segment)
        init_prompt = (
            f"Establish the introduction segment of a choose-your-own-adventure story of genre '{genre}' "
            f"matching the style '{art_style}'. Provide 100-150 words of introduction and exactly 3 options. "
            "Return only valid JSON."
        )
        
        with st.spinner("Connecting to Gemini Neural Net..."):
            raw_response = generate_story(chat, init_prompt)
            data = parse_json(raw_response)
            
        story_text = data.get("story_text", "")
        image_prompt = data.get("image_prompt", "")
        options = data.get("options", [])
        
        if not story_text or not isinstance(options, list) or len(options) != 3:
            raise ValueError("First transmission returned incomplete schema parameters.")
            
        # Write to state
        st.session_state.current_story = {
            "story_text": story_text,
            "image_prompt": image_prompt,
            "options": options
        }
        st.session_state.history.append({
            "chapter": 1,
            "story_text": story_text,
            "selected_option": "Initial Start"
        })
        
        # 3. Pull visuals (Phase 9 exception wrap)
        with st.spinner("Visualizing environment via cyber-net..."):
            try:
                img = generate_image(image_prompt)
                st.session_state.current_image = img
            except Exception as e:
                st.session_state.current_image = None
                st.toast("Image server busy")
                
        # 4. Pull audio (Phase 9 warnings)
        with st.spinner("Synthesizing audio voice links..."):
            try:
                aud = generate_audio(story_text)
                st.session_state.current_audio = aud
            except Exception as e:
                st.session_state.current_audio = None
                st.warning(f"Audio narration service warning: {str(e)}")
                
    except Exception as e:
        st.session_state.error_message = f"Failed to initialize adventure: {str(e)}"


def process_choice(selected_option: str) -> None:
    """Send the selected decision option to Gemini state, progress chapter, fetch image & audio."""
    st.session_state.error_message = None
    chat = st.session_state.chat
    
    if not chat:
        st.session_state.error_message = "Lost neural link. Please restart adventure."
        return
        
    try:
        # Prompt model with chosen option
        prompt = (
            f"The player selected option: '{selected_option}'.\n"
            "Write the response segment. Maintain narrative continuity based on player choice. "
            "Ensure the narration is 100-150 words. Output exactly 3 fresh choice options leading forward "
            "toward potential endings. Return only valid JSON."
        )
        
        # Max retries setup in case of temporary AI issues
        max_attempts = 2
        for attempt in range(max_attempts):
            try:
                with st.spinner("Streaming adventure neural links..."):
                    raw_response = generate_story(chat, prompt)
                    data = parse_json(raw_response)
                
                story_text = data.get("story_text", "")
                image_prompt = data.get("image_prompt", "")
                options = data.get("options", [])
                
                if story_text and isinstance(options, list) and len(options) == 3:
                    break
                else:
                    raise ValueError("Incorrect elements retrieved from neural link.")
            except Exception as e:
                if attempt == max_attempts - 1:
                    raise e
                    
        # Update progress trackers
        st.session_state.player_progress["chapter"] += 1
        st.session_state.player_progress["choices_made"].append(selected_option)
        
        st.session_state.current_story = {
            "story_text": story_text,
            "image_prompt": image_prompt,
            "options": options
        }
        st.session_state.history.append({
            "chapter": st.session_state.player_progress["chapter"],
            "story_text": story_text,
            "selected_option": selected_option
        })
        
        # 4. Generate Image (Fail Safe)
        with st.spinner("Synthesizing neural snapshot..."):
            try:
                img = generate_image(image_prompt)
                st.session_state.current_image = img
            except Exception:
                st.session_state.current_image = None
                st.toast("Image server busy")
                
        # 5. Generate Audio (Fail Safe)
        with st.spinner("Vocalizing text feedback..."):
            try:
                aud = generate_audio(story_text)
                st.session_state.current_audio = aud
            except Exception as e:
                st.session_state.current_audio = None
                st.warning(f"Audio narration service warning: {str(e)}")
                
    except Exception as e:
        st.session_state.error_message = f"Failed to process choice: {str(e)}"


# =====================================================================
# 5. RENDERING PIPELINE (UI LAYOUTS)
# =====================================================================

def render_story(chapter: int, story_text: str) -> None:
    """Render story text card in main panel using custom HTML styling."""
    html_markup = f"""
    <div class="glass-card story-panel">
        <div class="cyber-badge">CHAPTER {chapter}</div>
        <div class="story-header">TRANSMISSION ESTABLISHED</div>
        <div class="story-content">{story_text}</div>
    </div>
    """
    st.markdown(html_markup, unsafe_allow_html=True)


def render_buttons(options: List[str]) -> None:
    """Render options buttons dynamically in vertical stack."""
    st.markdown("""
    <div class="cyber-subtitle" style="text-align: left; margin: 15px 0 10px 0;">🎯 SELECT PATHWAY CORNERSTONE</div>
    """, unsafe_allow_html=True)
    
    for idx, option in enumerate(options):
        # Unique keys ensure Streamlit identifies separate actions
        if st.button(option, key=f"opt_choice_btn_{idx}"):
            process_choice(option)
            st.rerun()


def render_welcome_screen() -> None:
    """Render starting interface displaying introduction guidelines."""
    st.markdown("""
    <div class="cyber-title-card" style="margin-top: 20px;">
        <h1 class="animated-header">THE MULTI-MODAL VISUAL NOVEL</h1>
        <p class="cyber-subtitle">Gemini Neural Net Narrative Engine v2.0</p>
    </div>
    
    <div class="glass-card story-panel" style="max-width: 800px; margin: auto; border-left: 5px solid #8a2be2;">
        <div class="cyber-badge" style="background: linear-gradient(90deg, #ff007f 0%, #8a2be2 100%);">SYNAPTIC CONSOLE DISCONNECTED</div>
        <h3 style="font-family: 'Orbitron', sans-serif; color: #00f0ff; margin-bottom: 12px;">WELCOME, AGENT</h3>
        <p style="font-size: 1.1rem; line-height: 1.6; color: #e0d9f6; margin-bottom: 12px;">
            You are about to synchronize with a cybernetic choose-your-own-adventure simulation powered by generative intelligence.
        </p>
        <p style="font-size: 1.15rem; line-height: 1.6; color: #e0d9f6; font-weight: bold; margin-bottom: 8px;">
            INITIALIZATION SEQUENCE:
        </p>
        <ol style="color: #e0d9f6; font-size: 1rem; line-height: 1.8; padding-left: 20px; margin-bottom: 15px;">
            <li>Set your <strong>Gemini API Key</strong> in the sidebar configuration desk.</li>
            <li>Define the <strong>Story Genre</strong> (Sci-Fi, Fantasy, Horror, etc.).</li>
            <li>Select the generative <strong>Art Style</strong> for scenery synthesis.</li>
            <li>Initiate matrix build by clicking <strong>"Start Adventure"</strong> in the sidebar menu.</li>
        </ol>
        <p style="font-size: 1.1rem; color: #00f0ff; font-family: 'Share Tech Mono', monospace; margin: 15px 0 0 0;">
            &gt;&gt; ESTABLISH NEURAL COGNITIVE CONNECTION TO COMMENCE PROJECTION...
        </p>
    </div>
    """, unsafe_allow_html=True)


# =====================================================================
# 6. APP CONTROLLER (MAIN)
# =====================================================================

def main() -> None:
    # ------------------ SIDEBAR CONTROL DESK ------------------
    st.sidebar.markdown("""
    <div style="text-align: center; margin-bottom: 20px;">
        <h2 style="margin: 0; font-family: 'Orbitron', sans-serif; font-size: 1.6rem; color: #00f0ff;">🎮 LINK DESK</h2>
        <span style="font-family: 'Share Tech Mono', monospace; font-size: 0.8rem; color: #8a2be2;">CYBERNETICS LOGICAL BRIDGE</span>
    </div>
    """, unsafe_allow_html=True)
    
    # API key setup - checks environment as priority, fallback to input
    env_key = os.environ.get("GEMINI_API_KEY", "")
    key_help = "Enter your Google Gemini API Key. Click enter to save."
    
    if env_key:
        api_key = st.sidebar.text_input(
            "Gemini API Key", 
            value=env_key, 
            type="password", 
            help=key_help
        )
        st.sidebar.markdown(
            "<div style='margin-top: -15px; margin-bottom: 15px;'><span style='color: #39ff14; font-size:0.85rem; font-family:\"Share Tech Mono\";'>✓ API Key detected in environment.</span></div>", 
            unsafe_allow_html=True
        )
    else:
        api_key = st.sidebar.text_input(
            "Gemini API Key", 
            type="password", 
            placeholder="paste key here...", 
            help=key_help
        )
        st.sidebar.markdown(
            "<div style='margin-top: -15px; margin-bottom: 15px;'><span style='color: #ff007f; font-size:0.85rem; font-family:\"Share Tech Mono\";'>⚡ API Key missing. Please configure key.</span></div>", 
            unsafe_allow_html=True
        )
        
    st.sidebar.markdown("---")
    
    # Story configuration (Phase 1)
    genre = st.sidebar.selectbox(
        "Story Genre",
        ["Fantasy", "Sci-Fi", "Horror", "Mystery", "Adventure"],
        index=1 # Default Sci-Fi
    )
    
    art_style = st.sidebar.selectbox(
        "Scenery Art Style",
        ["Anime", "Realistic", "Concept Art", "Pixel Art", "Cyberpunk"],
        index=4 # Default Cyberpunk
    )
    
    # Main Adventure trigger
    if st.sidebar.button("🚀 Start Adventure", use_container_width=True, key="main_start_btn"):
        if not api_key:
            st.sidebar.error("⚡ Configure Gemini token first!")
        else:
            start_adventure(genre, art_style, api_key)
            st.rerun()
            
    # Utilities & Mission Controls (Phase 12)
    st.sidebar.markdown("---")
    st.sidebar.subheader("🛠️ NAVIGATION RECEPTIONS")
    
    if st.sidebar.button("🔄 Restart Story", use_container_width=True, key="restart_story_btn"):
        if not api_key:
            st.sidebar.error("⚡ Configure API key first!")
        elif st.session_state.chat is None:
            st.sidebar.warning("No adventure has been initialized.")
        else:
            start_adventure(genre, art_style, api_key)
            st.rerun()
            
    if st.sidebar.button("🧹 Clear History Logs", use_container_width=True, key="clear_history_btn"):
        # preserve segment but wipe choice diary list
        st.session_state.history = []
        st.session_state.player_progress["choices_made"] = []
        st.toast("Adventure history logs cleared.")
        st.rerun()
        
    if st.sidebar.button("🌌 New Adventure", use_container_width=True, key="reset_adventure_btn"):
        reset_story()
        st.toast("Narrative system offline. Start new adventure.")
        st.rerun()

    st.sidebar.markdown("""
    <div style="font-family: 'Share Tech Mono', monospace; font-size: 0.75rem; color: rgba(224, 217, 246, 0.4); text-align: center; margin-top: 30px;">
        CAPSTONE PROJECT v2.0<br/>
        MIRAI SCHOOL OF TECHNOLOGY
    </div>
    """, unsafe_allow_html=True)

    # ------------------ MAIN INTERFACE VIEWPORT ------------------
    if st.session_state.current_story is None:
        render_welcome_screen()
    else:
        # Title banner for active playing status
        st.markdown("""
        <div class="cyber-title-card" style="padding: 12px 24px; margin-bottom: 20px;">
            <h1 class="animated-header" style="font-size: 2.2rem; margin: 0;">THE MULTI-MODAL VISUAL NOVEL</h1>
            <p class="cyber-subtitle" style="margin: 0; font-size: 0.8rem;">Narrative Engine Active // Matrix Synchronized</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Display Core Error if one occurred
        if st.session_state.error_message:
            st.error(st.session_state.error_message)
            if st.button("🔌 Retry Last Neural Transmission", key="transmission_retry_btn"):
                if st.session_state.player_progress["chapter"] == 1:
                    start_adventure(genre, art_style, api_key)
                else:
                    # Retry the last selected option
                    last_opt = st.session_state.player_progress["choices_made"][-1]
                    process_choice(last_opt)
                st.rerun()
                
        # Primary game displays structure using 2 adaptive columns (Phase 11)
        col_view, col_text = st.columns([1.1, 1.0], gap="large")
        
        with col_view:
            # Main Scenery Image Card (Phase 5)
            st.markdown('<div class="cyber-subtitle" style="text-align: left; margin-bottom: 10px;">👁️‍🗨️ ENVIRONMENT RENDER</div>', unsafe_allow_html=True)
            if st.session_state.current_image:
                st.image(st.session_state.current_image, use_column_width=True)
            else:
                # Render beautiful cyberpunk local placeholder
                st.markdown("""
                <div style="aspect-ratio: 4/3; background: rgba(18, 10, 36, 0.65); border: 2px dashed rgba(138, 43, 226, 0.45); border-radius: 12px; display: flex; flex-direction: column; justify-content: center; align-items: center; color: #ff007f;">
                    <span style="font-size: 3rem; margin-bottom: 12px; animation: pulse 1.5s infinite ease-in-out;">👁️‍🗨️</span>
                    <span style="font-family: 'Share Tech Mono', monospace; font-size: 0.95rem; letter-spacing: 2px;">VISUAL RETINA offline</span>
                    <span style="font-family: 'Share Tech Mono', monospace; font-size: 0.75rem; color: rgba(224, 217, 246, 0.4); margin-top: 4px;">IMAGE SERVER SIGNALS EXPIRED</span>
                </div>
                """, unsafe_allow_html=True)
                
            # Main Auditory Speech Feed (Phase 6)
            st.markdown('<div class="cyber-subtitle" style="text-align: left; margin: 15px 0 10px 0;">🔊 NARRATION SPEECH FEED</div>', unsafe_allow_html=True)
            if st.session_state.current_audio:
                st.audio(st.session_state.current_audio, format="audio/mp3")
            else:
                # Render audio backup placeholder
                st.markdown("""
                <div style="background: rgba(18, 10, 36, 0.45); border: 1px dashed rgba(255, 0, 127, 0.35); border-radius: 8px; padding: 12px; text-align: center; color: rgba(224, 217, 246, 0.6); font-family: 'Share Tech Mono', monospace; font-size: 0.85rem;">
                    ⚠️ SPEECH FEED OFFLINE (audio engine warning)
                </div>
                """, unsafe_allow_html=True)
                
        with col_text:
            # Cognitive sync meter / chapter count
            chapter_num = st.session_state.player_progress["chapter"]
            max_log_len = 8 # estimated story loop length
            progress_percent = min(100, int((chapter_num / max_log_len) * 100))
            
            progress_bar_str = f"""
            <div style="margin-bottom: 15px;">
                <div style="display: flex; justify-content: space-between; font-family: 'Share Tech Mono', monospace; font-size: 0.8rem; color: #8a2be2; margin-bottom: 5px;">
                    <span>COGNITIVE LINK SYNC</span>
                    <span>{progress_percent}%</span>
                </div>
                <div style="height: 6px; background-color: rgba(255, 255, 255, 0.08); border-radius: 3px; overflow: hidden; border: 1px solid rgba(0, 240, 255, 0.15);">
                    <div style="height: 100%; width: {progress_percent}%; background: linear-gradient(90deg, #8a2be2 0%, #00f0ff 100%); box-shadow: 0 0 8px #00f0ff; border-radius: 3px; transition: width 0.5s ease-in-out;"></div>
                </div>
            </div>
            """
            st.markdown(progress_bar_str, unsafe_allow_html=True)
            
            # Interactive story card
            cur_segment = st.session_state.current_story
            render_story(chapter_num, cur_segment["story_text"])
            
            # Dynamic Buttons list (Phase 7)
            render_buttons(cur_segment["options"])
            
        # Display Logs / Historical Synaptic Diary at bottom (Phase 8/11)
        if st.session_state.history:
            st.markdown("---")
            st.markdown('<div class="cyber-subtitle" style="text-align: left; margin-bottom: 10px;">💾 SYNAPTIC DIARY ENTRIES</div>', unsafe_allow_html=True)
            
            log_entries = []
            for item in st.session_state.history:
                log_entries.append(
                    f'<div style="margin-bottom: 10px; border-left: 2px solid #8a2be2; padding-left: 10px;">'
                    f'<span style="color: #ff007f; font-weight: bold; font-family: \'Share Tech Mono\';">[CH {item["chapter"]} PROGRESS]</span> '
                    f'<span style="color: #00f0ff; font-weight: bold;">Option selected:</span> {item["selected_option"]}'
                    f'</div>'
                )
                
            entries_joined = "\n".join(log_entries)
            
            st.markdown(f"""
            <div class="terminal-card">
                <div class="terminal-header">
                    <span>COGNITIVE MATRIX TIMELINE</span>
                    <span style="font-size: 0.8rem; color: #39ff14;">CONNECTION: VERIFIED</span>
                </div>
                <div style="font-size: 0.95rem; line-height: 1.6;">
                    {entries_joined}
                    <div style="color: #39ff14; margin-top: 8px;">&gt;&gt; SYSTEM ACTIVE. STANDBY FOR SELECTION INTERPOLATION...</div>
                </div>
            </div>
            """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
