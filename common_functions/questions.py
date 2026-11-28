import json
import random

from groq import AsyncGroq
from core.config import settings


client = AsyncGroq(api_key=settings.LLM_API_KEY)

# Expand this to 100+ entries. A bigger list means fewer repeats.
SUBTOPICS = [
    "world rivers", "mountain ranges", "world capitals", "island nations",
    "deserts and oceans", "national flags", "world currencies",
    "Nobel Prize winners", "inventions of the 1800s", "famous scientists",
    "human body facts", "space exploration", "chemical elements",
    "ancient Egypt", "ancient Rome and Greece", "World War II",
    "Indian freedom struggle", "Indian states and culture", "Indian rivers and geography",
    "Olympic history", "cricket records", "football World Cups",
    "world mythology", "famous authors and novels", "classical music and composers",
    "Oscar-winning films", "famous painters and artworks", "world architecture and landmarks",
    "animal kingdom", "birds and insects", "plants and trees",
    "world religions and festivals", "languages of the world", "world cuisines",
    "famous explorers", "world inventions and inventors", "famous bridges and monuments",
    "Indian Constitution and government", "United Nations and world organizations",
    "computing and internet history",
]

DIFFICULTIES = ["easy", "medium", "hard"]

QUESTION_STYLES = [
    "a 'which of the following' question",
    "a 'who' question",
    "a 'where' question",
    "a 'which year' or 'when' question",
    "a 'which of these is NOT' question",
    "a 'what is the name of' question",
    "a 'how many' question",
]

SYSTEM_PROMPT = """
You are an expert quiz question generator.

Generate exactly {N} multiple-choice general knowledge questions.

### Constraints for each question
{CONSTRAINTS}

### Instructions

1. Each question must follow its own subtopic, difficulty and style above.
2. Each question must be about its given subtopic only.
3. All questions must be different from each other.
4. Avoid the most common or obvious question for each subtopic.
5. Exactly 4 options per question, with only ONE correct answer.
6. Options must be plausible.
7. Ensure factual accuracy.
8. Do not include explanations or hints.
9. The ans field must exactly match one option.
10. Return ONLY valid JSON. No Markdown or extra text.

### Required JSON Format

Keys must be question1 to question{N}, each with this structure:

{{
    "question1": {{
        "q": "Question text",
        "opt1": "Option A",
        "opt2": "Option B",
        "opt3": "Option C",
        "opt4": "Option D",
        "ans": "Exact correct option text"
    }}
}}
"""

REQUIRED_KEYS = {"q", "opt1", "opt2", "opt3", "opt4", "ans"}
MAX_ATTEMPTS = 3

- Exactly {NO_OF_QUESTIONS} questions.
- Exactly 4 options per question.
- Exactly one correct answer per question.
- Every ans must match one option.
- No additional keys.
"""

def _build_constraints(n: int) -> str:
    # Different subtopic for each question (repeat only if n > len(SUBTOPICS))
    if n <= len(SUBTOPICS):
        subtopics = random.sample(SUBTOPICS, n)
    else:
        subtopics = random.choices(SUBTOPICS, k=n)

    lines = []
    for i, subtopic in enumerate(subtopics, start=1):
        lines.append(
            f"- question{i}: subtopic = {subtopic}, "
            f"difficulty = {random.choice(DIFFICULTIES)}, "
            f"style = {random.choice(QUESTION_STYLES)}"
        )
    return "\n".join(lines)


def _validate(data: dict, n: int) -> dict:
    expected_keys = {f"question{i}" for i in range(1, n + 1)}

    if not isinstance(data, dict) or set(data.keys()) != expected_keys:
        raise ValueError(f"Response must contain exactly question1..question{n}")

    seen_questions = set()

    for key in expected_keys:
        question = data[key]

        if not isinstance(question, dict) or set(question.keys()) != REQUIRED_KEYS:
            raise ValueError(f"Invalid structure in {key}")

        for field, value in question.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Invalid or empty value in {key}.{field}")

        options = [question[f"opt{i}"] for i in range(1, 5)]

        if len(set(options)) != 4:
            raise ValueError(f"Duplicate options found in {key}")

        if options.count(question["ans"]) != 1:
            raise ValueError(f"Invalid correct answer in {key}")

        # Duplicate question inside the same response
        normalized = " ".join(question["q"].lower().split())
        if normalized in seen_questions:
            raise ValueError(f"Duplicate question text in {key}")
        seen_questions.add(normalized)

    return data


def _shuffle_options(data: dict, n: int) -> dict:
    result = {}

    for i in range(1, n + 1):
        key = f"question{i}"
        question = data[key]

        options = [question[f"opt{j}"] for j in range(1, 5)]
        random.shuffle(options)

        result[key] = {
            "q": question["q"],
            "opt1": options[0],
            "opt2": options[1],
            "opt3": options[2],
            "opt4": options[3],
            "ans": question["ans"],
        }

    return result


async def generate_questions():
    n = settings.NO_OF_QUESTIONS
    last_error = None

    for _ in range(MAX_ATTEMPTS):
        system_prompt = SYSTEM_PROMPT.format(
            N=n,
            CONSTRAINTS=_build_constraints(n),
        )

        completion = await client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "system", "content": system_prompt}],
            temperature=0.9,
            max_completion_tokens=512 * n + 1024,
            reasoning_effort="low",
            response_format={"type": "json_object"},
        )

        content = completion.choices[0].message.content

        try:
            if not content:
                raise ValueError("AI returned an empty response")

            data = _validate(json.loads(content), n)
            return _shuffle_options(data, n)

        except (ValueError, json.JSONDecodeError) as e:
            last_error = e

    raise ValueError(f"Failed after {MAX_ATTEMPTS} attempts: {last_error}")
