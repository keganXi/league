#!/usr/bin/env python3
"""
Pre-generate fictional footballer portrait images for the league simulator.

Run from backend/football:
    python generate_player_faces.py --pool both --count 100

The script writes images under media/upload/players/generated_faces/. It does
not modify the database or assign portraits to players. The game can assign a
portrait later when an academy prospect is promoted.
"""

from __future__ import annotations

import argparse
import random
from pathlib import Path

import torch
from diffusers import StableDiffusionPipeline


MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"

POOL_DESCRIPTORS = {
    "african": [
        "a dark-skinned West African man with close-cropped coiled hair",
        "a dark-skinned East African man with short natural hair",
        "a medium-dark-skinned Central African man with a neat fade haircut",
        "a deep-brown-skinned man with short twists",
        "a dark-skinned man with a shaved head",
        "a medium-brown-skinned North African man with thick dark hair",
        "a dark-skinned man with short curly hair and a neatly trimmed beard",
    ],
    "european": [
        "a fair-skinned Northern European man with short blond hair",
        "a fair-skinned Eastern European man with short brown hair",
        "a light-skinned Southern European man with dark wavy hair",
        "a fair-skinned man with ginger hair and light stubble",
        "a light olive-skinned Mediterranean man with short dark hair",
        "a fair-skinned man with a close-cropped haircut",
        "a light-skinned man with curly brown hair",
    ],
}

HAIR_DETAILS = [
    "with a modern short taper fade",
    "with a textured crop haircut",
    "with short natural curls",
    "with a clean buzz cut",
    "with medium-length wavy hair",
    "with a neat side-part haircut",
    "with short twists",
]
FACIAL_HAIR = [
    "clean-shaven",
    "with light stubble",
    "with a short neatly trimmed beard",
    "with a faint moustache",
]
AGES = ["19-year-old", "21-year-old", "23-year-old", "25-year-old", "27-year-old", "29-year-old", "31-year-old", "33-year-old"]


def build_prompt(pool: str, rng: random.Random) -> str:
    appearance = rng.choice(POOL_DESCRIPTORS[pool])
    hair = rng.choice(HAIR_DETAILS)
    facial_hair = rng.choice(FACIAL_HAIR)
    age = rng.choice(AGES)
    return (
        f"Photorealistic official football video game player portrait, {age} male "
        f"professional footballer, {appearance}, {hair}, {facial_hair}. "
        "Head and shoulders, facing camera, neutral confident expression, "
        "wearing a plain unbranded dark football training top, clean neutral "
        "light grey studio background, soft even sports-media portrait lighting, "
        "sharp natural facial detail, realistic skin texture, professional "
        "sports photography, centered composition, shoulders visible, "
        "square crop, no text, no watermark, no logos."
    )


def load_pipeline(device: str) -> StableDiffusionPipeline:
    dtype = torch.float16 if device == "mps" else torch.float32
    pipe = StableDiffusionPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=dtype,
        use_safetensors=True,
        safety_checker=None,
        requires_safety_checker=False,
    )
    pipe = pipe.to(device)
    # Keep memory use down on machines with unified/shared memory.
    pipe.enable_attention_slicing()
    pipe.enable_vae_slicing()
    return pipe


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Pre-generate fictional FIFA-style footballer face portraits."
    )
    parser.add_argument("--pool", choices=("african", "european", "both"), default="both")
    parser.add_argument("--count", type=int, default=25, help="Images to create per selected pool.")
    parser.add_argument("--output", type=Path, default=Path("media/upload/players/generated_faces"))
    parser.add_argument("--steps", type=int, default=20)
    parser.add_argument("--guidance", type=float, default=7.0)
    parser.add_argument("--seed", type=int, default=20261229)
    parser.add_argument("--device", choices=("auto", "mps", "cpu"), default="auto")
    parser.add_argument("--overwrite", action="store_true", help="Replace existing numbered images.")
    args = parser.parse_args()

    if args.count < 1:
        parser.error("--count must be at least 1")
    if args.steps < 1:
        parser.error("--steps must be at least 1")

    if args.device == "auto":
        device = "mps" if torch.backends.mps.is_available() else "cpu"
    else:
        device = args.device
    if device == "mps" and not torch.backends.mps.is_available():
        parser.error("MPS was requested but is not available in this PyTorch installation.")

    pools = ("african", "european") if args.pool == "both" else (args.pool,)
    rng = random.Random(args.seed)
    print(f"Device: {device}")
    print(f"Model: {MODEL_ID}")
    print("The model is downloaded on first run; generation is one image at a time.")

    pipe = load_pipeline(device)
    total_created = 0

    for pool in pools:
        output_dir = args.output / pool
        output_dir.mkdir(parents=True, exist_ok=True)
        for index in range(1, args.count + 1):
            target = output_dir / f"{pool}_{index:05d}.jpg"
            if target.exists() and not args.overwrite:
                continue

            image_seed = rng.randrange(0, 2**31 - 1)
            prompt = build_prompt(pool, rng)
            generator = torch.Generator(device="cpu").manual_seed(image_seed)
            result = pipe(
                prompt=prompt,
                negative_prompt=(
                    "woman, girl, child, cartoon, illustration, painting, "
                    "anime, deformed face, asymmetrical eyes, extra facial features, "
                    "blurry, low quality, multiple people, text, watermark, logo, "
                    "football jersey sponsor"
                ),
                height=512,
                width=512,
                num_inference_steps=args.steps,
                guidance_scale=args.guidance,
                generator=generator,
            )
            result.images[0].convert("RGB").save(target, format="JPEG", quality=92, optimize=True)
            total_created += 1
            print(f"[{pool}] saved {target} (seed {image_seed})")

    print(f"Finished. Created {total_created} portraits.")
    print(f"Portrait folders: {args.output.resolve()}")
    print("No player records or database rows were changed.")


if __name__ == "__main__":
    main()
