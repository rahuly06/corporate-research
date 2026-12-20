# Corporate Research | AI Interview Coach

Research a role from public job listings, then practice an interview based on the evidence. Enter a company and job title to generate a role profile, answer one question at a time, and request a scorecard with specific ways to improve.

**Python 3.12 · LangGraph · Streamlit · Gemini · Tavily · OpenAI**

## Try a session

For example, enter **Stripe** and **Machine Learning Engineer**. Review the sources and inferred requirements before answering. A practice question might ask how you would measure fraud detection performance when labels arrive late. Type `exit` or `quit` for feedback on your answers.

This is an illustrative example. Actual questions depend on the search results. The profile is an estimate, and the score is practice feedback from a model.

## Run locally

Clone the project and create a virtual environment with Python 3.12.

```sh
git clone https://github.com/rahuly06/corporate-research.git
cd corporate-research
python -m venv .venv
```

| Platform | Activate | Create local settings |
| --- | --- | --- |
| Windows PowerShell | `.\.venv\Scripts\Activate.ps1` | `Copy-Item .env.example .env` |
| macOS or Linux | `source .venv/bin/activate` | `cp .env.example .env` |

Install the dependencies with `python -m pip install -r requirements.txt`. Fill in the three values in your local `.env` file before launching.

| Variable | Provider | Purpose |
| --- | --- | --- |
| `GOOGLE_API_KEY` | Gemini 2.5 Flash | Draft the search query and synthesize the profile |
| `TAVILY_API_KEY` | Tavily | Retrieve up to five web results |
| `OPENAI_API_KEY` | GPT-4o mini | Ask follow-up questions and evaluate answers |

**Web interface** — Run `python -m streamlit run streamlit_app.py --server.address 127.0.0.1`, open the local URL and choose **Start job scan**. Use **Reset** to clear the current session.

**Terminal** — Run `python -m src.main` from the repository root and follow the prompts.

## How it works

```mermaid
flowchart TD
    A[Company and job title] --> B[Generate query and search]
    B --> C[Reconstruct role profile]
    C --> D[Ask one question]
    D --> E{User input}
    E -->|Answer| F[Append to transcript]
    F --> D
    E -->|Exit or quit| G[Generate scorecard]
```

Both interfaces use [the same workflow](src/workflow.py). Each new session gets a unique thread ID. The graph checkpoints the [role profile and transcript](src/state.py) in memory, so a follow-up answer goes directly to the interviewer without another search.

| Component | Responsibility |
| --- | --- |
| [Search](src/search_agent.py) | Collect URLs and snippets. Stop if no usable results are available. |
| [Reconstruction](src/reconstruction_agent.py) | Summarize tools, responsibilities, qualifications and interview topics. Request citations and explicit labels for inferences. |
| [Interview](src/interview_agent.py) | Use the profile and transcript to choose the next question. |
| [Evaluation](src/evaluator_agent.py) | Return a score out of 10, strengths, gaps and suggested answers. |

## Offline tests

After installing dependencies, run the graph tests without API keys.

```sh
python -m unittest discover -s tests -v
```

The [tests](tests/test_workflow.py) replace provider calls with deterministic outputs and exercise LangGraph routing, transcript retention, input validation and session isolation.

## Limits and privacy

- Search results can be outdated or refer to a different role. Check the original listings before relying on a requirement. The app uses live web retrieval without a persistent vector index.
- Live runs send queries, source excerpts and interview content to external providers according to their roles above. API charges may apply. Use fictional examples in place of confidential work or personal data.
- Keep keys in your local `.env`. Restart the app after changing them. The application stores session state in memory and does not provide permanent transcript storage.
