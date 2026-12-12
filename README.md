
# سنڌي تعليم ايجنٽ | SindhiEduAgent
<p align="center">
  <img src="assets/cover.png" alt="SindhiEduAgent Cover" width="700">
</p>

<p align="center">
  A human-centered learning assistant for students and teachers in Sindh, Pakistan.
</p>


### A Human-Centered AI Teaching Assistant for Sindhi Primary Education

SindhiEduAgent is an educational AI assistant designed to support primary-level learning in Sindhi. It combines a curated educational knowledge base with a lightweight, task-oriented agent to help students explore lessons, ask educational questions, and practice their knowledge.

The platform also supports teachers by preparing lesson outlines and generating formative assessments.

## Features

- **Student Learning Assistant:** Answers student questions using knowledge-base retrieval.
- **Subject-Based Learning:** Explore lessons across five educational subjects.
- **Teacher Assistant:** Prepare structured lesson outlines based on available learning materials.
- **Quiz Generation:** Generate subject-specific practice quizzes.
- **Assessment and Feedback:** Evaluate student answers and display practice scores.
- **Human-in-the-Loop:** Encourages teacher review and oversight of educational content.

## Technology Stack

- Python
- Streamlit
- Pandas
- CSV-based educational knowledge base

## Dataset and Knowledge Base

SindhiEduAgent uses a curated Sindhi educational knowledge base containing **211 learning records** across five categories.

| Category          | Records |
|-------------------|--------:|
| Sindhi Alphabet   | 30      |
| Vocabulary        | 50      |
| Basic Grammar     | 30      |
| Mathematics       | 50      |
| General Knowledge | 51      |
| **Total**         | **211** |

**Dataset location:** `data/sindhiedu_knowledge_base.csv`

**Data Quality Notice:** All 211 records currently have the status `draft_needs_Sindhi_teacher_review`. The dataset requires validation by qualified Sindhi-language educators before classroom deployment.

## Project Architecture

The application follows a lightweight retrieval-based architecture:

```text
Students / Teachers
        |
        v
Streamlit Interface
        |
        v
SindhiEduAgent Controller
        |
        v
Educational Knowledge Base
        |
        v
Learning Activities and Assessment
```

The agent provides:

- Question answering through token-overlap retrieval.
- Lesson browsing and retrieval.
- Teacher lesson-outline preparation.
- Quiz generation and answer evaluation.

The current implementation uses deterministic Python functions rather than a large language model. It does not require a paid AI API.

## Installation and Setup

Python 3.10 or newer is recommended.

### 1. Clone the Repository

```bash
git clone https://github.com/kousarraza/SindhiEduAgent.git
cd SindhiEduAgent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
streamlit run app.py
```

The application will normally be available at:

`http://localhost:8501`

## Deployment

### Live Application

Access SindhiEduAgent here:

**[Open SindhiEduAgent](https://sindhieduagent.streamlit.app/)**

### Deploy Your Own Instance

The application can be deployed using [Streamlit Community Cloud](https://share.streamlit.io/).

1. Fork or upload the project to a GitHub repository.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your GitHub account.
4. Select your `SindhiEduAgent` repository.
5. Set the main application file to `app.py`.
6. Click **Deploy**.



No API key is required for the current implementation.

## Limitations and Responsible Use

- The educational knowledge base requires review by qualified Sindhi-language teachers.
- The retrieval mechanism uses token overlap and may not recognize every paraphrased question.
- Quiz distractors are selected from other answers in the same subject and may occasionally be ambiguous.
- Generated lesson outlines and assessments require teacher review.
- The application is a learning-support tool, not an official curriculum or a replacement for teachers.
- Avoid entering sensitive student information.

## Future Improvements

- Expand the Sindhi educational knowledge base.
- Improve Sindhi-language question understanding.
- Introduce more advanced NLP-based retrieval.
- Add additional educational subjects and grade levels.
- Improve assessment and personalized learning features.
- Incorporate feedback from Sindhi-language educators.

## Repository Topics

`education` `sindhi` `artificial-intelligence` `ai-agent` `edtech` `streamlit` `natural-language-processing` `low-resource-languages`

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
