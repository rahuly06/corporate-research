import streamlit as st

from src.workflow import answer as answer_payload, build_graph, new_session, start


def reset_session():
    for key in ("current_state", "config", "workflow", "job_title", "company_name", "started"):
        st.session_state.pop(key, None)


def run_turn(payload):
    try:
        state = st.session_state.workflow.invoke(payload, config=st.session_state.config)
    except Exception:
        st.error("Could not complete this step. Check your API keys, quota and connection.")
        st.stop()
    st.session_state.current_state = state


def start_pipeline(company_name, job_title):
    reset_session()
    st.session_state.workflow = build_graph()
    st.session_state.config = new_session()
    run_turn(start(company_name, job_title))
    st.session_state.started = True
    st.session_state.company_name = company_name
    st.session_state.job_title = job_title


def submit_user_answer(answer):
    run_turn(answer_payload(answer))


def evaluate_interview():
    run_turn({"next_step": "evaluate"})


st.set_page_config(page_title="Interview Coach", page_icon=":briefcase:", layout="wide")

st.title("Corporate Research | Interview Coach")
st.caption("Enter a target company and role, then practice a mock interview driven by the same graph workflow as the CLI app.")

sidebar = st.sidebar
sidebar.title("Session controls")
company_name = sidebar.text_input("Company name", value=st.session_state.get("company_name", ""))
job_title = sidebar.text_input("Job title", value=st.session_state.get("job_title", ""))

col1, col2 = sidebar.columns(2)
start_button = col1.button("Start job scan")
reset_button = col2.button("Reset")

if reset_button:
    reset_session()
    st.rerun()

if start_button and not (company_name.strip() and job_title.strip()):
    st.warning("Enter a company and job title.")
elif start_button:
    with st.spinner("Scanning the role and generating your initial interview question..."):
        start_pipeline(company_name, job_title)
    st.rerun()

if not st.session_state.get("started"):
    st.info("Use the sidebar to start a new mock interview session.")
    st.stop()

current_state = st.session_state.get("current_state", {})

with st.container():
    blueprint = current_state.get("reconstructed_blueprint")
    if blueprint:
        st.subheader("Reconstructed job blueprint")
        st.markdown(blueprint)

    transcript = current_state.get("interview_transcript", [])
    if transcript:
        st.subheader("Interview transcript")
        for item in transcript:
            if item.startswith("Interviewer:"):
                with st.chat_message("assistant"):
                    st.write(item.replace("Interviewer:", "", 1).strip())
            elif item.startswith("Candidate User Answer:"):
                with st.chat_message("user"):
                    st.write(item.replace("Candidate User Answer:", "", 1).strip())

    evaluation_report = current_state.get("evaluation_report")
    if evaluation_report:
        st.subheader("Evaluation report")
        st.markdown(evaluation_report)

    if not evaluation_report:
        if transcript:
            latest_question = transcript[-1]
            if latest_question.startswith("Interviewer:"):
                st.info("Answer the latest interview question below.")

        answer = st.chat_input("Enter an answer, or type exit for feedback")
        if answer:
            if answer.strip().lower() in {"exit", "quit"}:
                with st.spinner("Generating final evaluation..."):
                    evaluate_interview()
                st.rerun()
            else:
                with st.spinner("Generating the next question..."):
                    submit_user_answer(answer)
                st.rerun()
