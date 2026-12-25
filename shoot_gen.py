#!/usr/bin/env python3
"""
Generate or update index.md for a shoot folder.

First run:   creates index.md with placeholder title/description.
Later runs:  re-scans images/cover/imageDims only — preserves
             title, description, date, and any other existing
             fields (instagramUrls, featuredImages, order, etc.)

Usage:
    python generate_shoot.py <shoot_folder>

Requires:
    pip install Pillow python-frontmatter
"""

import os
import sys
from datetime import date
from PIL import Image
import frontmatter


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
COVER_NAMES = {"hero", "cover", "_hero", "_cover"}


def find_images(folder):
    return sorted(
        f for f in os.listdir(folder)
        if os.path.splitext(f)[1].lower() in IMAGE_EXTENSIONS
    )


def get_dims(folder, images):
    dims = {}
    for img in images:
        path = os.path.join(folder, img)
        try:
            with Image.open(path) as im:
                dims[img] = im.size  # (width, height)
        except Exception as e:
            print(f"  Warning: could not read dimensions for {img}: {e}")
    return dims


def pick_cover(images, dims, existing_cover=None):
    # Keep the existing cover if it's still a valid image in this post
    if existing_cover:
        name = existing_cover.replace("./", "")
        if name in images:
            return existing_cover

    # Prefer an explicitly-named cover/hero file
    for img in images:
        name = os.path.splitext(img)[0].lower()
        if name in COVER_NAMES:
            return f"./{img}"

    # Prefer the first landscape image (width > height)
    for img in images:
        w, h = dims.get(img, (0, 0))
        if w > h:
            return f"./{img}"

    # Fall back to the first image if nothing is landscape
    return f"./{images[0]}"


def generate_index_md(folder):
    folder = os.path.normpath(folder)

    if not os.path.isdir(folder):
        print(f"Error: '{folder}' is not a directory.")
        sys.exit(1)

    images = find_images(folder)
    if not images:
        print(f"Error: No images found in '{folder}'.")
        sys.exit(1)

    shoot_name = os.path.basename(folder)
    output_path = os.path.join(folder, "index.md")
    dims = get_dims(folder, images)

    is_update = os.path.exists(output_path)
    post = frontmatter.load(output_path) if is_update else frontmatter.Post("")

    existing_cover = post.get("cover")
    post["cover"] = pick_cover(images, dims, existing_cover)
    post["images"] = [f"./{img}" for img in images]
    post["imageDims"] = {
        f"./{img}": {"width": w, "height": h} for img, (w, h) in dims.items()
    }

    # only fill these in if this is a brand new post — never clobber edits
    if "title" not in post.metadata:
        post["title"] = shoot_name
    if "description" not in post.metadata:
        post["description"] = ""
    if "date" not in post.metadata:
        post["date"] = date.today()

    with open(output_path, "w") as f:
        frontmatter.dump(post, f, sort_keys=False)

    print(f"{'Updated' if is_update else 'Generated'}: {output_path}")
    print(f"  Cover:  {post['cover']}")
    print(f"  Images: {len(images)}")
    print(f"  Dims:   {len(dims)}/{len(images)} computed")
    if not is_update:
        print("\nDon't forget to fill in the title and description!")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python shoot_gen.py <shoot_folder>")
        sys.exit(1)

    generate_index_md(sys.argv[1])