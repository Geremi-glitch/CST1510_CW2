
"""
ai.py - Ask an AI model questions about your own data.

Groq and OpenAI both use the openai Python library.
Only the connection settings change.
"""

from openai import OpenAI, OpenAIError

# Choose Groq as our AI provider
AI_PROVIDER = "groq"

AI_SETTINGS = {
    "groq": {
    "base_url": "https://api.groq.com/openai/v1",
    "model": "openai/gpt-oss-120b"
},
    "openai": {
        "base_url": None,
        "model": "gpt-4o-mini"
    },
}

# Instructions for how the AI should answer questions
SYSTEM_PROMPT = (
    "You are a careful data assistant inside a small app. "
    "You are given a summary of the app's dataset. Answer using "
    "only that summary. If the summary does not contain the answer, "
    "say so instead of guessing. Keep answers short."
)


def build_data_summary(df, sample_rows=5):
    """Create a short summary of the dataset for the AI."""

    lines = [
        f"The dataset has {len(df)} rows and these columns: "
        f"{', '.join(df.columns)}."
    ]

    numbers = df.select_dtypes("number").drop(
        columns=["row_id"], errors="ignore"
    )

    if not numbers.empty:
        lines.append("Numeric columns (count, mean, min, max):")
        lines.append(
            numbers.describe()
            .loc[["count", "mean", "min", "max"]]
            .round(2)
            .to_string()
        )

    for column in df.select_dtypes(exclude="number").columns:
        if 1 < df[column].nunique() <= 20:
            counts = df[column].value_counts().head(10)
            lines.append(
                f"Rows per {column}: "
                + ", ".join(f"{k}: {v}" for k, v in counts.items())
            )

    lines.append(f"First {sample_rows} rows:")
    lines.append(df.head(sample_rows).to_string(index=False))

    return "\n".join(lines)


def make_client(api_key):
    """Connect to the selected AI provider."""

    settings = AI_SETTINGS[AI_PROVIDER]

    return OpenAI(
        api_key=api_key,
        base_url=settings["base_url"]
    )


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Send a question about the dataset and return the AI's answer."""

    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."

        client = make_client(api_key)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},
    ]

    messages += history or []
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        )

    except OpenAIError as error:
        return f"The AI service returned an error: {error}"

    return response.choices[0].message.content
