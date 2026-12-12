from pathlib import Path
import re
import random
import pandas as pd

CATEGORY_LABELS = {
    "alphabet": "سنڌي الفابيٽ / Sindhi Alphabet",
    "vocabulary": "لفظ / Vocabulary",
    "grammar": "گرامر / Basic Grammar",
    "mathematics": "رياضي / Mathematics",
    "general_knowledge": "عام ڄاڻ / General Knowledge",
}

DATA_PATH = Path(__file__).parent / "data" / "sindhiedu_knowledge_base.csv"

def load_knowledge_base(path=DATA_PATH):
    df = pd.read_csv(path, keep_default_na=False, dtype=str).fillna("")
    required = {
        "id", "category", "grade_level", "topic", "title",
        "content_sindhi", "content_english", "question_sindhi",
        "answer_sindhi", "answer_english", "keywords"
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(sorted(missing))}")
    for col in required:
        df[col] = df[col].astype(str).fillna("")
    return df

def normalize(text):
    text = str(text or "").lower()
    text = re.sub(r"[^\w\u0600-\u06FF]+", " ", text)
    return [t for t in text.split() if len(t) > 1]

class SindhiEduAgent:
    """Small, transparent educational agent using retrieval and task tools."""
    def __init__(self, df=None):
        self.df = df if df is not None else load_knowledge_base()

    def answer_question(self, question, category=None):
        q_tokens = set(normalize(question))
        pool = self.df
        if category:
            pool = pool[pool["category"] == category]
        if pool.empty:
            return None

        scored = []
        for _, row in pool.iterrows():
            searchable = " ".join([
                row.get("title", ""), row.get("topic", ""),
                row.get("content_sindhi", ""), row.get("content_english", ""),
                row.get("question_sindhi", ""), row.get("answer_sindhi", ""),
                row.get("answer_english", ""), row.get("keywords", "")
            ])
            tokens = set(normalize(searchable))
            overlap = len(q_tokens & tokens)
            # Exact substring matches help with short Sindhi letter questions.
            exact_bonus = 0
            for field in ["title", "content_sindhi", "question_sindhi", "answer_sindhi", "keywords"]:
                val = str(row.get(field, ""))
                if question.strip() and question.strip() in val:
                    exact_bonus += 3
            score = overlap + exact_bonus
            if score > 0:
                scored.append((score, row.to_dict()))
        if not scored:
            return None
        scored.sort(key=lambda x: x[0], reverse=True)
        best_score, best = scored[0]
        # Avoid returning an unrelated item for a weak match.
        if best_score < 1:
            return None
        return best

    def create_lesson_outline(self, category, grade, topic="", limit=4):
        pool = self.df[self.df["category"] == category].copy()
        if pool.empty:
            return []
        grade = str(grade)
        grade_match = pool["grade_level"].astype(str).apply(
            lambda x: grade in x.replace(" ", "").split("-") or x == grade or x == "1-3"
        )
        filtered = pool[grade_match]
        if not filtered.empty:
            pool = filtered
        if topic.strip():
            q = set(normalize(topic))
            pool["_score"] = pool.apply(
                lambda r: len(q & set(normalize(" ".join([r["title"], r["topic"], r["keywords"], r["content_english"], r["content_sindhi"]])))),
                axis=1
            )
            pool = pool.sort_values("_score", ascending=False)
            if pool["_score"].max() == 0:
                return []
        return pool.head(limit).drop(columns=["_score"], errors="ignore").to_dict("records")

    def generate_quiz(self, category, count=5):
        pool = self.df[
            (self.df["category"] == category) &
            (self.df["question_sindhi"].str.strip() != "") &
            (self.df["answer_sindhi"].str.strip() != "")
        ].copy()
        if len(pool) < 3:
            return []
        count = min(int(count), len(pool))
        sample = pool.sample(n=count, random_state=None).to_dict("records")
        all_answers = list(dict.fromkeys(
            a for a in pool["answer_sindhi"].astype(str).tolist() if a.strip()
        ))
        quiz = []
        for row in sample:
            correct = row["answer_sindhi"].strip()
            distractors = [a for a in all_answers if a.strip() != correct]
            random.shuffle(distractors)
            options = [correct] + distractors[:3]
            # For very small answer pools, keep at least two options.
            options = list(dict.fromkeys(options))
            random.shuffle(options)
            quiz.append({
                "id": row["id"],
                "title": row["title"],
                "question_sindhi": row["question_sindhi"],
                "question_english": row.get("content_english", ""),
                "correct_answer": correct,
                "options": options,
            })
        return quiz

    def evaluate_quiz(self, quiz, submitted_answers):
        details = []
        score = 0
        for item in quiz:
            selected = submitted_answers.get(item["id"])
            correct = selected == item["correct_answer"]
            score += int(correct)
            details.append({
                "question": item["question_sindhi"],
                "selected_answer": selected or "No answer",
                "correct_answer": item["correct_answer"],
                "correct": correct,
            })
        total = len(quiz)
        return {
            "score": score,
            "total": total,
            "percentage": round((score / total) * 100) if total else 0,
            "details": details,
        }
