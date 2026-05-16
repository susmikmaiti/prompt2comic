import torch
from diffusers import StableDiffusionPipeline
import os

def load_pipeline():
    """Load Stable Diffusion once, reuse for all panels."""
    device = (
        "mps"
        if torch.backends.mps.is_available()
        else "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    pipe = StableDiffusionPipeline.from_pretrained(
        "runwayml/stable-diffusion-v1-5",
        torch_dtype=torch.float16 if device == "cuda" else torch.float32,
        safety_checker=None
    ).to(device)

    pipe.enable_attention_slicing()
    return pipe, device


def generate_all_images(prompts, output_dir="comic_panels"):
    """
    Generate 6 images from SD prompts.
    Works on MPS or CPU without producing black images.
    """

    os.makedirs(output_dir, exist_ok=True)

    pipe, device = load_pipeline()
    paths = []

    for i in range(1, 7):
        prompt = prompts[f"Prompt{i}"]

        print(f"\n🎨 Generating Panel {i}...")
        image = pipe(prompt, num_inference_steps=35, guidance_scale=7.5).images[0]

        file_path = os.path.join(output_dir, f"panel_{i}.png")
        image.save(file_path)
        paths.append(file_path)
        
        

        print(f"✅ Saved: {file_path}")

    return paths
