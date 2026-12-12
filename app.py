import streamlit as st
from agent import SindhiEduAgent, CATEGORY_LABELS, load_knowledge_base

st.set_page_config(
    page_title="SindhiEduAgent",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.block-container {padding-top: 1.5rem; max-width: 1150px;}
.hero {padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(120deg,#123b50,#187a72); color: white; margin-bottom: 1rem;}
.hero h1 {color:white; margin:0; font-size:2.2rem;}
.hero p {color:#e6fffa; margin:.4rem 0 0 0;}
.sindhi {font-size:1.35rem; line-height:2; direction:rtl; text-align:right;}
.small-note {font-size:.85rem; color: #777;}
</style>
""", unsafe_allow_html=True)

# ========== PROJECT COVER IMAGE ==========
# ========== SMALL CENTERED COVER IMAGE ==========
col1, col2, col3 = st.columns([1, 8, 1])

with col2:
    st.image(
        "assets/cover.png",
        width=400
        
    )


@st.cache_resource
def get_agent():
    return SindhiEduAgent()

agent = get_agent()
df = agent.df

with st.sidebar:
    st.title("📚 SindhiEduAgent")
    st.caption("AI-supported learning for Sindhi primary education")
    page = st.radio(
        "Choose workspace",
        ["Student Learning", "Teacher Assistant", "Quiz & Assessment", "About & Data"],
        index=0
    )
    st.divider()
    st.markdown("**Learning levels**")
    st.caption("Designed around the uploaded knowledge base for Grades 1–3.")
    st.caption("Teacher review is required before classroom use.")

st.markdown("""
<div class="hero">
  <h1>سنڌي تعليم ايجنٽ | SindhiEduAgent</h1>
  <p>A human-centered learning assistant for students and teachers in Sindh, Pakistan.</p>
</div>
""", unsafe_allow_html=True)

if page == "Student Learning":
    st.subheader("🌱 Student Learning Assistant")
    st.write("Ask a question in Sindhi or English, or explore a subject below.")
    cats = list(CATEGORY_LABELS.keys())
    chosen = st.selectbox("Choose a subject", cats, format_func=lambda x: CATEGORY_LABELS[x])
    q = st.text_input("Ask your question / پنهنجو سوال لکو", placeholder="مثال: سنڌي ڪهڙي طرف کان پڙهبي آهي؟")
    c1, c2 = st.columns([1, 4])
    with c1:
        ask = st.button("Ask the learning agent", type="primary", use_container_width=True)
    with c2:
        st.caption("The agent searches the curated knowledge base and shows the matching learning item.")

    if ask:
        if not q.strip():
            st.warning("Please enter a question.")
        else:
            result = agent.answer_question(q, category=chosen)
            if result:
                st.success("A relevant learning item was found.")
                st.markdown(f"### {result['title']}")
                st.markdown(f"<div class='sindhi'>{result['content_sindhi']}</div>", unsafe_allow_html=True)
                if result.get("content_english"):
                    st.write(result["content_english"])
                st.markdown("**Question / سوال**")
                st.markdown(f"<div class='sindhi'>{result['question_sindhi']}</div>", unsafe_allow_html=True)
                st.markdown("**Answer / جواب**")
                st.markdown(f"<div class='sindhi'>{result['answer_sindhi']}</div>", unsafe_allow_html=True)
                st.caption(f"Knowledge item: {result['id']} · Grade: {result['grade_level']} · Topic: {result['topic']}")
                st.info("Learning support only: a teacher should verify content and explain it where needed.")
            else:
                st.warning("I could not find a close match in the current knowledge base. Try a shorter question or select another subject.")
    st.divider()
    st.subheader("Explore lessons")
    lesson_df = df[df["category"] == chosen]
    if lesson_df.empty:
        st.info("No lessons are currently available in this category.")
    else:
        labels = lesson_df.apply(lambda r: f"{r['id']} — {r['title']} (Grade {r['grade_level']})", axis=1).tolist()
        selected_label = st.selectbox("Select a lesson", labels, key="lesson_select")
        selected_id = selected_label.split(" — ")[0]
        row = lesson_df[lesson_df["id"] == selected_id].iloc[0].to_dict()
        with st.expander("Open selected lesson", expanded=True):
            st.markdown(f"**{row['title']}**")
            st.markdown(f"<div class='sindhi'>{row['content_sindhi']}</div>", unsafe_allow_html=True)
            st.write(row["content_english"])
            st.caption(f"{row['id']} · Grade {row['grade_level']}")

elif page == "Teacher Assistant":
    st.subheader("👩‍🏫 Teacher Assistant")
    st.write("Prepare a short lesson outline from the available educational content.")
    col1, col2 = st.columns(2)
    with col1:
        category = st.selectbox("Subject", list(CATEGORY_LABELS.keys()), format_func=lambda x: CATEGORY_LABELS[x], key="teacher_cat")
    with col2:
        grade = st.selectbox("Grade", ["1", "2", "3", "1-2", "1-3"], index=0)
    topic = st.text_input("Lesson topic (optional)", placeholder="e.g. letters, addition, family")
    if st.button("Prepare lesson outline", type="primary"):
        outline = agent.create_lesson_outline(category, grade, topic)
        if not outline:
            st.warning("No matching material found. Try another subject, grade, or topic.")
        else:
            st.markdown("### Suggested lesson outline")
            st.markdown(f"**Subject:** {CATEGORY_LABELS[category]}  ·  **Grade:** {grade}")
            st.markdown("**Learning materials**")
            for item in outline:
                with st.container(border=True):
                    st.markdown(f"**{item['title']}**")
                    st.markdown(f"<div class='sindhi'>{item['content_sindhi']}</div>", unsafe_allow_html=True)
                    st.write(item["content_english"])
                    st.caption(f"Knowledge item {item['id']}")
            st.info("Teacher-in-the-loop: review, adapt and approve this outline before teaching. This is a suggested plan, not an official curriculum.")

elif page == "Quiz & Assessment":
    st.subheader("📝 Quiz & Assessment")
    st.write("Create a short practice quiz from the selected subject.")
    category = st.selectbox("Quiz subject", list(CATEGORY_LABELS.keys()), format_func=lambda x: CATEGORY_LABELS[x], key="quiz_cat")
    count = st.slider("Number of questions", min_value=3, max_value=10, value=5)
    if st.button("Generate quiz", type="primary"):
        quiz = agent.generate_quiz(category, count)
        if not quiz:
            st.warning("Not enough question-and-answer items in this category.")
        else:
            st.session_state["active_quiz"] = quiz
            st.session_state["quiz_submitted"] = False
            st.session_state["quiz_category"] = category

    quiz = st.session_state.get("active_quiz", [])
    if quiz:
        st.markdown(f"### {CATEGORY_LABELS[st.session_state.get('quiz_category', category)]} practice")
        with st.form("quiz_form"):
            answers = {}
            for i, item in enumerate(quiz, start=1):
                st.markdown(f"**{i}. {item['question_sindhi']}**")
                st.caption(item["question_english"] if item.get("question_english") else item["title"])
                answers[item["id"]] = st.radio(
                    "Choose your answer",
                    item["options"],
                    index=None,
                    key=f"ans_{item['id']}",
                    label_visibility="collapsed",
                )
            submitted = st.form_submit_button("Submit answers", type="primary")
        if submitted:
            result = agent.evaluate_quiz(quiz, answers)
            st.session_state["quiz_result"] = result
            st.session_state["quiz_submitted"] = True
        if st.session_state.get("quiz_submitted"):
            result = st.session_state["quiz_result"]
            st.metric("Your score", f"{result['score']} / {result['total']}", f"{result['percentage']}%")
            for detail in result["details"]:
                if detail["correct"]:
                    st.success(f"{detail['question']} — Correct")
                else:
                    st.error(f"{detail['question']} — Correct answer: {detail['correct_answer']}")
            st.caption("Assessment is formative practice. The teacher should interpret results in context.")

elif page == "About & Data":
    st.subheader("ℹ️ About SindhiEduAgent")
    st.write("""
    SindhiEduAgent is a prototype educational assistant for primary-level learning in Sindhi.
    It combines a curated knowledge base with task-specific functions for lesson retrieval,
    teacher lesson preparation, quiz generation and answer evaluation.
    """)
    st.markdown("### Knowledge base summary")
    st.dataframe(
        df.groupby("category").agg(items=("id", "count"), grades=("grade_level", lambda x: ", ".join(sorted(set(map(str, x)))))).reset_index(),
        use_container_width=True,
        hide_index=True
    )
    st.metric("Total knowledge items", len(df))
    #st.warning("Dataset quality notice: all uploaded records are marked draft_needs_Sindhi_teacher_review. Have a qualified Sindhi-language teacher review the content before real classroom use.")
    st.markdown("### Human oversight")
    st.write("The application offers learning suggestions and practice feedback. Teachers remain responsible for checking accuracy, selecting appropriate content and making educational decisions.")
    st.markdown("### Current limitations")
    st.write("- The agent retrieves from the supplied CSV; it does not independently verify facts.")
    st.write("- Quiz distractors are generated from other answers in the same subject and may occasionally be ambiguous.")
    st.write("- No student personal data is required. Avoid entering sensitive information.")
    st.markdown("### Project team") 
    st.write("By Kousar Raza")
    st.write("Built for the Agent Stack 48 hackathon.")
