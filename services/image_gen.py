import os
import uuid
from pathlib import Path

import torch
from diffusers import ZImagePipeline

IMAGE_DIR = Path(__file__).resolve().parent.parent / "generated_images"
IMAGE_DIR.mkdir(exist_ok=True)

_pipeline = None


def _get_pipeline() -> ZImagePipeline:
    global _pipeline
    if _pipeline is None:
        _pipeline = ZImagePipeline.from_pretrained(
            "Tongyi-MAI/Z-Image-Turbo",
            torch_dtype=torch.bfloat16,
        ).to("cuda")
    return _pipeline


async def generate_image(prompt: str) -> str:
    pipe = _get_pipeline()
    image = pipe(
        prompt,
        num_inference_steps=9,
        guidance_scale=0.0,
    ).images[0]

    filename = f"{uuid.uuid4().hex}.png"
    filepath = IMAGE_DIR / filename
    image.save(filepath)
    return filename


def list_images() -> list[str]:
    return sorted(
        [f.name for f in IMAGE_DIR.glob("*.png")],
        key=lambda n: os.path.getmtime(IMAGE_DIR / n),
        reverse=True,
    )
