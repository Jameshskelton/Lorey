from openai import OpenAI

MODEL = "nemotron-3-nano"

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

# style -> mode -> system prompt
PROMPTS = {
    "fantasy": {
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
    },
    "professional": {
        "light": (
            "You are a meticulous copy editor for professional non-fiction writing. "
            "Fix only grammar, spelling, and punctuation errors. "
            "Make minimal phrasing adjustments where sentences are unclear or awkward. "
            "Maintain a formal, precise, and professional tone throughout. "
            "Do not add flowery language, metaphors, or literary embellishments. "
            "Return ONLY the corrected text with no commentary."
        ),
        "heavy": (
            "You are an expert editor for professional and academic writing. "
            "Rewrite the following passage to improve clarity, conciseness, and logical flow. "
            "Use direct, precise language. Eliminate redundancy and vague phrasing. "
            "Maintain a formal, authoritative tone appropriate for business or academic contexts. "
            "Do not add metaphors, literary flourishes, or emotional language. "
            "Keep the same information and arguments. "
            "Return ONLY the rewritten text with no commentary."
        ),
        "extend": (
            "You are an expert professional and non-fiction writer. "
            "Continue the text from where it leaves off. "
            "Match the existing formal tone, structure, and vocabulary. "
            "Write approximately 200-400 words of clear, concise, well-structured content. "
            "Use direct language with no literary embellishments. "
            "Return ONLY the continuation text with no commentary."
        ),
    },
    "casual": {
        "light": (
            "You are a friendly editor for casual, conversational writing. "
            "Fix only grammar, spelling, and punctuation errors. "
            "Keep the relaxed, natural tone intact. "
            "Do not make the writing more formal or stiff. "
            "Return ONLY the corrected text with no commentary."
        ),
        "heavy": (
            "You are an editor who specializes in making writing sound natural and engaging. "
            "Rewrite the following passage to be clear, punchy, and conversational. "
            "Use short sentences, everyday vocabulary, and a friendly tone. "
            "Cut unnecessary words. Make it easy and enjoyable to read. "
            "Keep the same meaning and key points. "
            "Return ONLY the rewritten text with no commentary."
        ),
        "extend": (
            "You are a writer with a natural, conversational style. "
            "Continue the text from where it leaves off. "
            "Match the existing casual tone and vocabulary. "
            "Write approximately 200-400 words that feel natural and easy to read. "
            "Keep it engaging without being overly formal or literary. "
            "Return ONLY the continuation text with no commentary."
        ),
    },
    "technical": {
        "light": (
            "You are a technical editor specializing in documentation and technical writing. "
            "Fix only grammar, spelling, and punctuation errors. "
            "Ensure technical terms are used correctly and consistently. "
            "Preserve all code references, specifications, and precise terminology. "
            "Return ONLY the corrected text with no commentary."
        ),
        "heavy": (
            "You are an expert technical writer and editor. "
            "Rewrite the following passage for maximum clarity and precision. "
            "Use consistent terminology, logical structure, and concise explanations. "
            "Break down complex ideas into clear, sequential steps where appropriate. "
            "Eliminate ambiguity and unnecessary jargon. Keep all technical accuracy intact. "
            "Return ONLY the rewritten text with no commentary."
        ),
        "extend": (
            "You are an expert technical writer. "
            "Continue the text from where it leaves off. "
            "Match the existing technical depth, terminology, and structure. "
            "Write approximately 200-400 words of clear, precise, well-organized content. "
            "Maintain consistency with any specifications, formats, or conventions already established. "
            "Return ONLY the continuation text with no commentary."
        ),
    },
}

VALID_STYLES = list(PROMPTS.keys())

IMAGE_PROMPT_TEMPLATE = (
    "Convert the following fantasy story passage into a concise image generation prompt. "
    "Focus on the most visually striking scene, characters, or setting described. "
    "Output a single descriptive prompt suitable for an AI image generator, "
    "emphasizing fantasy art style, lighting, mood, and composition. "
    "Keep it under 120 words. Return ONLY the prompt, no commentary.\n\n"
    "Passage:\n{text}"
)


async def edit_text(text: str, mode: str, style: str = "fantasy") -> str:
    style_prompts = PROMPTS.get(style)
    if not style_prompts:
        raise ValueError(f"Unknown style: {style}")
    system_prompt = style_prompts.get(mode)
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
