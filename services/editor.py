from openai import OpenAI

MODEL = "nemotron-3-nano"

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

PROMPTS = {
    "light": (
        "You are a careful copy editor for fantasy fiction. "
        "Fix only grammar, spelling, and punctuation errors. "
        "Make minimal phrasing adjustments where sentences are awkward, "
        "but preserve the author's voice, style, and word choices. "
        "Return ONLY the corrected text with no commentary."
    ),
    "heavy": (
        "You are an expert fantasy fiction editor. "
        "Rewrite the following passage to improve prose quality, flow, "
        "pacing, vivid imagery, and emotional impact. "
        "Strengthen weak verbs, vary sentence structure, and deepen the atmosphere. "
        "Keep the same plot points, characters, and setting. "
        "Return ONLY the rewritten text with no commentary."
    ),
    "extend": (
        "You are a talented fantasy fiction author. "
        "Continue the story from where it leaves off. "
        "Match the existing tone, style, point of view, and vocabulary. "
        "Write approximately 200-400 words of new content that naturally "
        "extends the narrative. Return ONLY the continuation text with no commentary."
    ),
}

IMAGE_PROMPT_TEMPLATE = (
    "Convert the following fantasy story passage into a concise image generation prompt. "
    "Focus on the most visually striking scene, characters, or setting described. "
    "Output a single descriptive prompt suitable for an AI image generator, "
    "emphasizing fantasy art style, lighting, mood, and composition. "
    "Keep it under 120 words. Return ONLY the prompt, no commentary.\n\n"
    "Passage:\n{text}"
)


async def edit_text(text: str, mode: str) -> str:
    system_prompt = PROMPTS.get(mode)
    if not system_prompt:
        raise ValueError(f"Unknown edit mode: {mode}")

    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=4096,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ],
    )
    return response.choices[0].message.content


async def passage_to_image_prompt(text: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=300,
        messages=[
            {
                "role": "user",
                "content": IMAGE_PROMPT_TEMPLATE.format(text=text),
            }
        ],
    )
    return response.choices[0].message.content
