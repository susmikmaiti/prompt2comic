from PIL import Image, ImageDraw, ImageFont
import os

def merge_images_grid(image_paths, story_json, output_dir="comic_panels", output_file="comic_page.png"):
    """
    Merge 6 comic panel images into a 3×2 grid and add the dialogue text
    below each panel based on the story JSON.

    Saves final comic to: comic_panels/comic_page.png
    """

    os.makedirs(output_dir, exist_ok=True)

    # Load all panels
    imgs = [Image.open(p).convert("RGB") for p in image_paths]

    # Dimensions of one panel
    w, h = imgs[0].size

    text_height = 180  # space under each panel for dialogue text

    # Canvas size: 3 images per row × 2 rows
    final_width = w * 3
    final_height = (h + text_height) * 2

    final_img = Image.new("RGB", (final_width, final_height), "white")
    draw = ImageDraw.Draw(final_img)

    # Load font (macOS safe)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 20)
    except:
        font = ImageFont.load_default()

    # Render each panel + dialogue
    for i, img in enumerate(imgs):
        row = i // 3
        col = i % 3

        # Panel position
        x = col * w
        y = row * (h + text_height)

        # Place image
        final_img.paste(img, (x, y))

        # Build text for this panel
        panel_key = f"Panel{i+1}"
        panel_data = story_json.get(panel_key, {})

        text_block = "\n".join([f"{speaker}: {line}" for speaker, line in panel_data.items()])

        # Draw white box for text
        text_top = y + h
        draw.rectangle([x, text_top, x + w, text_top + text_height], fill="white")

        # Add wrapped text
        wrapped = wrap_text(text_block, font, w - 20)
        draw.text((x + 10, text_top + 10), "\n".join(wrapped), fill="black", font=font)

    # Save result
    save_path = os.path.join(output_dir, output_file)
    final_img.save(save_path)
    print(f"✅ Final comic saved at: {save_path}")

    return save_path


def wrap_text(text, font, max_width):
    """
    Wraps text into multiple lines so it fits inside a given width.
    """
    words = text.split()
    lines = []
    current = ""

    for word in words:
        test_line = f"{current} {word}".strip()

        width = font.getbbox(test_line)[2] - font.getbbox(test_line)[0]

        if width <= max_width:
            current = test_line
        else:
            lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines
