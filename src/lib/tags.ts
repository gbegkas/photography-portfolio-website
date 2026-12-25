import { getCollection } from "astro:content";

export function tagSlug(tag: string) {
  return tag.trim().normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, "-").replace(/^-+|-+$/g, "");
}

export function siteUrl(path: string) {
  return `${import.meta.env.BASE_URL.replace(/\/$/, "")}/${path.replace(/^\//, "")}`;
}

export async function getTagGroups() {
  const [shoots, equestrian] = await Promise.all([
    getCollection("shoots"), getCollection("equestrian"),
  ]);
  const posts = [
    ...shoots.map(post => ({ ...post, href: siteUrl(`/shoots/${post.slug}`) })),
    ...equestrian.map(post => ({ ...post, href: siteUrl(`/projects/galloping_hooves/${post.slug}`) })),
  ].sort((a, b) => b.data.date.getTime() - a.data.date.getTime());
  const groups = new Map<string, { slug: string; label: string; posts: typeof posts }>();
  for (const post of posts) {
    const seen = new Set<string>();
    for (const tag of post.data.tags ?? []) {
      const slug = tagSlug(tag);
      if (!slug || seen.has(slug)) continue;
      seen.add(slug);
      if (!groups.has(slug)) groups.set(slug, { slug, label: tag.trim(), posts: [] });
      groups.get(slug)!.posts.push(post);
    }
  }
  return [...groups.values()].sort((a, b) => a.label.localeCompare(b.label));
}
