import os
import streamlit as st
from dotenv import load_dotenv
from src.utils.helpers import *
from src.genrator.question_generator import QuestionGenerator

load_dotenv()

# -------------------------------
# Custom Styling (CSS)
# -------------------------------
st.markdown("""
<style>
.main {
    background-color: #0E1117;
}
.title {
    font-size: 40px;
    font-weight: bold;
    color: #4CAF50;
}
.subtitle {
    font-size: 18px;
    color: #AAAAAA;
}
.card {
    padding: 20px;
    border-radius: 15px;
    background-color: #1E1E1E;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.5);
}
</style>
""", unsafe_allow_html=True)


def main():
    st.set_page_config(page_title="Study Buddy AI", page_icon="🎧", layout="wide")

    # -------------------------------
    # Session State Init
    # -------------------------------
    if 'quiz_manager' not in st.session_state:
        st.session_state.quiz_manager = QuizManager()

    if 'quiz_generated' not in st.session_state:
        st.session_state.quiz_generated = False

    if 'quiz_submitted' not in st.session_state:
        st.session_state.quiz_submitted = False

    if 'rerun_trigger' not in st.session_state:
        st.session_state.rerun_trigger = False

    # -------------------------------
    # HERO SECTION
    # -------------------------------
    col1, col2 = st.columns([2,1])

    with col1:
        st.markdown('<div class="title">🎧 Study Buddy AI</div>', unsafe_allow_html=True)
        st.markdown('<div class="subtitle">Your AI-powered smart quiz assistant</div>', unsafe_allow_html=True)

    with col2:
        st.image("https://cdn-icons-png.flaticon.com/512/3135/3135755.png", width=120)

    st.markdown("---")

    # -------------------------------
    # SIDEBAR SETTINGS
    # -------------------------------
    st.sidebar.header("⚙️ Quiz Settings")

    question_type = st.sidebar.selectbox(
        "Question Type",
        ["Multiple Choice", "Fill in the Blank"]
    )

    topic = st.sidebar.text_input("Enter Topic", placeholder="AI, DBMS, History...")

    difficulty = st.sidebar.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Hard"]
    )

    num_questions = st.sidebar.slider("Number of Questions", 1, 10, 5)

    # -------------------------------
    # GENERATE QUIZ
    # -------------------------------
    if st.sidebar.button("🚀 Generate Quiz"):
        st.session_state.quiz_submitted = False

        generator = QuestionGenerator()
        success = st.session_state.quiz_manager.generate_questions(
            generator, topic, question_type, difficulty, num_questions
        )

        st.session_state.quiz_generated = success
        rerun()

    # -------------------------------
    # QUIZ SECTION
    # -------------------------------
    if st.session_state.quiz_generated and st.session_state.quiz_manager.questions:

        st.markdown("## 📝 Quiz")

        st.session_state.quiz_manager.attempt_quiz()

        if st.button("✅ Submit Quiz"):
            st.session_state.quiz_manager.evaluate_quiz()
            st.session_state.quiz_submitted = True
            rerun()

    # -------------------------------
    # RESULTS SECTION
    # -------------------------------
    if st.session_state.quiz_submitted:

        st.markdown("## 📊 Results")

        results_df = st.session_state.quiz_manager.generate_result_dataframe()

        if not results_df.empty:
            correct_count = results_df["is_correct"].sum()
            total_questions = len(results_df)
            score_percentage = (correct_count / total_questions) * 100

            # Metrics Row
            col1, col2, col3 = st.columns(3)

            col1.metric("Total Questions", total_questions)
            col2.metric("Correct Answers", correct_count)
            col3.metric("Score", f"{score_percentage:.2f}%")

            st.progress(score_percentage / 100)

            st.markdown("---")

            # Question-wise Feedback
            for _, result in results_df.iterrows():
                with st.container():
                    if result['is_correct']:
                        st.success(f"✅ Q{result['question_number']}: {result['question']}")
                    else:
                        st.error(f"❌ Q{result['question_number']}: {result['question']}")
                        st.write(f"**Your Answer:** {result['user_answer']}")
                        st.write(f"**Correct Answer:** {result['correct_answer']}")

            st.markdown("---")

            # SAVE RESULTS
            if st.button("💾 Save Results"):
                saved_file = st.session_state.quiz_manager.save_to_csv()

                if saved_file:
                    with open(saved_file, 'rb') as f:
                        st.download_button(
                            label="⬇️ Download Results",
                            data=f.read(),
                            file_name=os.path.basename(saved_file),
                            mime='text/csv'
                        )
                else:
                    st.warning("No results available")


if __name__ == "__main__":
    main()