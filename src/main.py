"""Terminal interface. Run with python -m src.main."""
from .workflow import answer, build_graph, new_session, start


def run_application():
    print("Corporate Research | Interview Coach")
    company = input("Company: ")
    role = input("Job title: ")
    workflow = build_graph()
    config = new_session()
    state = workflow.invoke(start(company, role), config=config)
    print(state["reconstructed_blueprint"])
    print("Type exit or quit for feedback.")
    while True:
        print(state["interview_transcript"][-1])
        response = input("You: ").strip()
        if response.lower() in {"exit", "quit"}:
            report = workflow.invoke({"next_step": "evaluate"}, config=config)
            print(report["evaluation_report"])
            break
        if response:
            state = workflow.invoke(answer(response), config=config)


if __name__ == "__main__":
    try:
        run_application()
    except (RuntimeError, ValueError) as error:
        raise SystemExit(str(error)) from None
