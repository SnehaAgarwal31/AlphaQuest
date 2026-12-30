
import streamlit as st
import time
import sys
from pathlib import Path

# Allow imports from the project root
sys.path.append(
    str(Path(__file__).resolve().parent.parent)
)

from logic.game import (
    load_words,
    generate_letter,
    generate_letters,
    validate_word,
    get_suggestions
)


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="AlphaQuest",
    page_icon="🔠",
    layout="centered"
)


# ---------------- CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #10121c;
    color: white;
}

.main-title {
    text-align: center;
    font-size: 65px;
    font-weight: 800;
    margin-top: 35px;
    margin-bottom: 0px;
}

.subtitle {
    text-align: center;
    color: #b7b7c5;
    font-size: 18px;
    margin-bottom: 45px;
}

.letter-box {
    background: #202435;
    border: 2px solid #42485e;
    border-radius: 18px;
    padding: 25px;
    text-align: center;
    font-size: 45px;
    font-weight: bold;
    color: white;
}

.heart {
    font-size: 35px;
    margin: 5px;
    -webkit-text-stroke: 1px red;
}

.red-heart {
    color: red;
}

.black-heart {
    color: #10121c;
}

.success-message {
    text-align: center;
    font-size: 22px;
    color: #80e6ad;
    margin-top: 20px;
}

.hint-word {
    text-align: center;
    background: #202435;
    padding: 10px;
    margin: 8px auto;
    border-radius: 10px;
    width: 60%;
    font-size: 20px;
}

div.stButton > button {
    border-radius: 30px;
    font-weight: bold;
    padding: 10px 30px;
    border: none;
}

</style>
""", unsafe_allow_html=True)


# ---------------- TITLE ----------------

st.markdown("""
<div class="main-title">
    <span style="color:#f6c94a;">A</span><span style="color:white;">lpha</span><span style="color:#75caff;">Q</span><span style="color:white;">uest</span>
</div>

<div class="subtitle">
    Find the word. Connect the letters.
</div>
""", unsafe_allow_html=True)


# ---------------- LOAD WORDS ----------------

@st.cache_data
def get_words():
    return load_words()


words = get_words()


# ---------------- SESSION STATE ----------------

defaults = {
    "game_started": False,
    "start_letter": "",
    "end_letter": "",
    "hearts": 3,
    "game_over": False,
    "won": False,
    "show_hints": False,
    "feedback": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------------- FUNCTIONS ----------------

def reset_game():

    st.session_state.game_started = False
    st.session_state.start_letter = ""
    st.session_state.end_letter = ""
    st.session_state.hearts = 3
    st.session_state.game_over = False
    st.session_state.won = False
    st.session_state.show_hints = False
    st.session_state.feedback = ""


def display_hearts():

    heart_html = ""

    for i in range(3):

        if i < st.session_state.hearts:
            heart_html += (
                '<span class="heart red-heart">♥</span>'
            )
        else:
            heart_html += (
                '<span class="heart black-heart">♥</span>'
            )

    st.markdown(
        f"<div style='text-align:center'>{heart_html}</div>",
        unsafe_allow_html=True
    )


def display_letters(start, end):

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            f'<div class="letter-box">{start}</div>',
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f'<div class="letter-box">{end}</div>',
            unsafe_allow_html=True
        )


def start_animation():

    # Choose the final challenge first
    final_start, final_end = generate_letters(words)

    left = st.empty()
    right = st.empty()

    # Both letters roll together
    for _ in range(20):

        left.markdown(
            f'<div class="letter-box">{generate_letter()}</div>',
            unsafe_allow_html=True
        )

        right.markdown(
            f'<div class="letter-box">{generate_letter()}</div>',
            unsafe_allow_html=True
        )

        time.sleep(0.1)

    # Starting letter stops
    left.markdown(
        f'<div class="letter-box">{final_start}</div>',
        unsafe_allow_html=True
    )

    # Ending letter continues for another 0.5 seconds
    for _ in range(5):

        right.markdown(
            f'<div class="letter-box">{generate_letter()}</div>',
            unsafe_allow_html=True
        )

        time.sleep(0.1)

    # Ending letter stops
    right.markdown(
        f'<div class="letter-box">{final_end}</div>',
        unsafe_allow_html=True
    )

    st.session_state.start_letter = final_start
    st.session_state.end_letter = final_end
    st.session_state.game_started = True


# ---------------- START SCREEN ----------------

if not st.session_state.game_started:

    st.markdown(
        "<div style='text-align:center'>",
        unsafe_allow_html=True
    )

    if st.button(
        "✨  START GAME  ✨",
        use_container_width=True
    ):

        start_animation()
        st.rerun()


# ---------------- GAME SCREEN ----------------

else:

    st.markdown(
        "<h3 style='text-align:center;'>Your Letters</h3>",
        unsafe_allow_html=True
    )

    display_letters(
        st.session_state.start_letter,
        st.session_state.end_letter
    )

    st.write("")

    display_hearts()

    st.write("")

    # ---------------- ACTIVE GAME ----------------

    if (
        not st.session_state.game_over
        and not st.session_state.won
    ):

        st.markdown(
            "<h4 style='text-align:center;'>"
            "Enter a word matching both letters"
            "</h4>",
            unsafe_allow_html=True
        )

        with st.form("answer_form"):

            answer = st.text_input(
                "Your answer",
                placeholder="Type your word here(min 3 letters)...",
                label_visibility="collapsed"
            )

            submitted = st.form_submit_button(
                "SUBMIT",
                use_container_width=True
            )

        if submitted:

            if not answer.strip():

                st.warning("Please enter a word.")

            else:

                result = validate_word(
                    answer,
                    st.session_state.start_letter,
                    st.session_state.end_letter
                )

                if result is None:

                    st.error(
                        "Dictionary connection failed. "
                        "Please try again."
                    )

                elif result:

                    st.session_state.won = True
                    st.rerun()

                else:

                    st.session_state.hearts -= 1

                    if st.session_state.hearts == 0:
                        st.session_state.game_over = True

                    st.session_state.feedback = (
                        "Incorrect answer! Try again."
                    )

                    st.rerun()

        if st.session_state.feedback:
            st.warning(st.session_state.feedback)


    # ---------------- WIN SCREEN ----------------

    if st.session_state.won:

        if st.session_state.hearts == 3:

            message = "🏆 Perfect! You got it on your first try!"

        elif st.session_state.hearts == 2:

            message = "🎉 Well done! You solved it after one mistake!"

        else:

            message = "🔥 That was close! You solved it with one heart left!"

        st.markdown(
            f'<div class="success-message">{message}</div>',
            unsafe_allow_html=True
        )

        st.write("")

        if st.button("PLAY AGAIN", use_container_width=True):

            reset_game()
            st.rerun()


    # ---------------- GAME OVER ----------------

    if st.session_state.game_over:

        st.error("💔 Game Over! You ran out of chances.")

        if not st.session_state.show_hints:

            if st.button(
                "Wanna know a few answers?",
                use_container_width=True
            ):

                st.session_state.show_hints = True
                st.rerun()

        else:

            st.markdown(
                "<h4 style='text-align:center;'>"
                "Here are five possible answers:"
                "</h4>",
                unsafe_allow_html=True
            )

            suggestions = get_suggestions(
                words,
                st.session_state.start_letter,
                st.session_state.end_letter
            )

            for word in suggestions:

                st.markdown(
                    f'<div class="hint-word">{word.title()}</div>',
                    unsafe_allow_html=True
                )

            st.write("")

            if st.button(
                "PLAY AGAIN",
                use_container_width=True
            ):

                reset_game()
                st.rerun()
