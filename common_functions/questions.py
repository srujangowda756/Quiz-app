
import json
from groq import AsyncGroq
from core.config import settings


client = AsyncGroq(api_key=settings.LLM_API_KEY)


SYSTEM_PROMPT = """
You are an expert quiz question generator.

Generate exactly {NO_OF_QUESTIONS} multiple-choice questions.

### Input Parameters
- Topic: {TOPIC}
- Number of Questions: {NO_OF_QUESTIONS}

### Instructions

1. Generate exactly {NO_OF_QUESTIONS} unique questions.
2. Every question must have exactly 4 options.
3. Each question must have only ONE correct answer.
4. Options must be relevant and plausible.
5. Avoid duplicate questions.
6. Ensure factual accuracy.
7. Do not include explanations or hints.
8. Randomize the correct answer position.
9. The ans field must exactly match one option.
10. Return ONLY valid JSON.
11. Do not include Markdown or additional text.

### Required JSON Format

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

### Validation

- Exactly {NO_OF_QUESTIONS} questions.
- Exactly 4 options per question.
- Exactly one correct answer per question.
- Every ans must match one option.
- No additional keys.
"""


async def generate_questions():

    topic = settings.TOPIC
    n = settings.NO_OF_QUESTIONS

    system_prompt = SYSTEM_PROMPT.format(
        TOPIC=topic,
        NO_OF_QUESTIONS=n
    )

    completion = await client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": system_prompt
            }
        ],
        temperature=0.7,
        max_completion_tokens=4096,
        reasoning_effort="low",
        response_format={"type": "json_object"},
    )

    content = completion.choices[0].message.content

    if not content:
        raise ValueError("AI returned an empty response")

    try:
        questions = json.loads(content)

    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response: {e}")

    # Validate top-level response
    if not isinstance(questions, dict):
        raise ValueError("Response must be a JSON object")

    # Validate question count
    if len(questions) != n:
        raise ValueError(
            f"Expected {n} questions, got {len(questions)}"
        )

    # Validate each question
    required_keys = {
        "q", "opt1", "opt2", "opt3", "opt4", "ans"
    }

    for i in range(1, n + 1):

        key = f"question{i}"

        if key not in questions:
            raise ValueError(f"Missing {key}")

        question = questions[key]

        if not isinstance(question, dict):
            raise ValueError(f"{key} must be an object")

        if set(question.keys()) != required_keys:
            raise ValueError(f"Invalid structure in {key}")

        # Validate non-empty string values
        for field, value in question.items():

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"Invalid or empty value in {key}.{field}"
                )

        # Validate options
        options = [
            question["opt1"],
            question["opt2"],
            question["opt3"],
            question["opt4"]
        ]

        if len(set(options)) != 4:
            raise ValueError(
                f"Duplicate options found in {key}"
            )

        # Validate correct answer
        if options.count(question["ans"]) != 1:
            raise ValueError(
                f"Invalid correct answer in {key}"
            )

    return questions
