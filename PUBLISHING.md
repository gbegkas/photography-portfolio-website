# Publishing a photo series

## How the site works

- `src/content/shoots/<folder>/index.md` defines a portfolio series shown on the home page and at `/shoots/<slug>`. The home page sorts series by date, newest first.
- `src/content/equestrian/<folder>/index.md` defines a Galloping Hooves series shown at `/projects/galloping_hooves/<slug>`. Its listing sorts by `order`, ascending.
- Both collections use the schema in `src/content/config.ts`. Astro generates the series pages from the Markdown entries.
- The gallery and cover URLs are built by `src/lib/cdn.ts` from the collection name, raw folder name and filename. Images are served from Cloudflare using thumbnail and full-size transformations. The gallery uses the dimensions in the frontmatter for layout and opens images in a lightbox.
- Markdown below the frontmatter is optional series text. Portfolio series also support Instagram embeds.

## Combined generation and upload

From the project root, with the Python dependencies, Node dependencies and your existing `rclone` remote available, run

```sh
./publish-shoot.sh "src/content/shoots/Coastal morning"
```

For Galloping Hooves, pass a folder under `src/content/equestrian/` instead.

The command generates or refreshes `index.md`, pauses for you to review and edit it, runs the Astro build, then copies the folder to `r2:light-lens-photos/<collection>/<folder>`. It excludes Markdown and .DS_Store files. It uses `rclone copy` and does not delete remote files. After a successful upload, it stages the series folder, commits it with the message `<folder name> post`, and runs `git push` on the current branch. Press Ctrl+C at the review prompt to stop before uploading. Run it in an interactive terminal so the prompt can be answered. The script stops at the start if other changes are already staged. It skips the commit if the series has no staged changes, then pushes the current branch. A push can also include earlier unpushed commits on that branch.

The push publishes the commit to your configured Git remote. Website deployment depends on your existing deployment setup. The command does not post to Instagram. If the build or upload fails, the command stops before committing. If the push fails, the local commit remains; retry the push when ready. The generator refreshes the image list on every run, so recheck any custom ordering.

## Create a series

1. Choose the collection and create a folder, for example `src/content/shoots/Coastal morning/`. Use a unique folder name. The folder determines the generated page slug, while the CDN uses the original folder name.
2. Place the exported photos directly in that folder. The generator accepts JPG, JPEG, PNG and WebP. Name the preferred cover `cover.jpg` or `hero.jpg`, or select it in the Markdown later. Keep filenames consistent with the uploaded copies.
3. From the project root, generate the frontmatter. The Python script requires Pillow and python-frontmatter. If needed, create a virtual environment and install them with `python3 -m pip install Pillow python-frontmatter` in that environment.

   ```sh
   python3 shoot_gen.py "src/content/shoots/Coastal morning"
   ```

   For an equestrian series, use the same command with `src/content/equestrian/<folder>`.

4. Edit `index.md` in the folder. Set the title, description and date. Add optional fields or Markdown text as desired. A minimal example is below.

   ```yaml
   ---
   title: Coastal morning
   description: Early light along the coast
   date: 2026-06-15
   cover: ./cover.jpg
   images:
     - ./cover.jpg
     - ./01.jpg
   imageDims:
     ./cover.jpg:
       width: 2500
       height: 1667
     ./01.jpg:
       width: 1667
       height: 2500
   ---
   ```

5. Upload the exported photos to the Cloudflare R2 bucket `light-lens-photos` location matching the collection and folder. For this example the object keys are `shoots/Coastal morning/cover.jpg` and `shoots/Coastal morning/01.jpg`. For Galloping Hooves use `equestrian/<folder>/<filename>`. Preserve spelling, capitalization and spaces. Every image and cover referenced in the Markdown must exist at the matching location. `shoot_gen.py` generates Markdown only. Use `publish-shoot.sh` to build and upload in one workflow, or run the copy separately.
6. Run `npm run dev` and open the series from the home page or Galloping Hooves listing. Check the cover, gallery, lightbox and ordering. The local site still loads photos from the CDN, so upload them before checking.
7. Run `npm run build` to verify the Astro build. The combined command stages the series folder according to Git's ignore rules. For a manual workflow, commit and push the files you intend to publish.

## Frontmatter reference

| Field | Use |
| --- | --- |
| `title` | Required series title. |
| `description` | Optional short text shown on cards and the series hero. |
| `date` | Required date. Controls home page order. |
| `cover` | Required filename, normally written as `./cover.jpg`. |
| `images` | Required list of filenames in gallery order. |
| `imageDims` | Optional map from the exact image path to its width and height in pixels. The generator fills this in. |
| `order` | Optional number, defaults to 0. Used for Galloping Hooves ordering. |
| `featuredImages` | Optional list of zero-based gallery indexes displayed larger in the portfolio gallery. |
| `instagramUrls` | Optional list of Instagram post URLs for portfolio embeds. |

Add prose after the closing `---` to display an introduction. Galloping Hooves currently has no Instagram embed section or featured-image layout.

## Updating an existing series

Add or remove the local photos, then rerun `shoot_gen.py` with the same folder path. It rescans the folder, replaces `images` and `imageDims`, and keeps the existing cover if the file still exists. Otherwise it prefers a named cover or hero, then a landscape image, then the first image. It preserves existing metadata and Markdown text.

The generated image list is sorted by filename. Edit its order after generation if needed, and adjust any `featuredImages` indexes to match. A later run resets the image order again. Check the frontmatter after each run and upload new or renamed files to the matching CDN location.

## Troubleshooting

- **Missing photos:** compare the collection, raw folder name and filename in R2 with the Markdown. The URL helper encodes spaces and other characters automatically.
- **Wrong cover:** check `cover` and confirm that exact file exists in R2.
- **Unexpected order:** check the date for portfolio cards, `order` for Galloping Hooves cards, and the `images` list for gallery order.
- **Generator cannot import modules:** install Pillow and python-frontmatter in the Python environment used to run the script.
- **Build fails:** check YAML indentation and required fields against `src/content/config.ts`.

## Tags

Add tags by hand to a post's frontmatter. There is no predefined list.

```yaml
tags:
  - Traveling
  - Scotland
  - Astrophotography
```

The Tags navigation link opens the index at `/tags`. Selecting a tag shows all series using it, and each post also links to its tags. Tags work for both portfolio and Galloping Hooves posts. Names are normalized into URL slugs, so capitalization and punctuation variants that produce the same slug share a page. Use consistent spelling for each tag. Posts without tags continue to work normally.
