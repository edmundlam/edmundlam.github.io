import rss from "@astrojs/rss";
import type { APIContext } from "astro";
import { getCollection } from "astro:content";
import { PAGES, SITE } from "../config";

export async function GET(context: APIContext) {
    if (PAGES.blog.isActive === false) {
        return new Response(null, { status: 404 });
    }

    const posts = (await getCollection("posts")).sort(
        (a, b) => new Date(b.data.date ?? 0).getTime() - new Date(a.data.date ?? 0).getTime(),
    );

    return rss({
        title: SITE.title,
        description: SITE.desc,
        site: context.site ?? SITE.website,
        items: posts.map((post) => ({
            title: post.data.title,
            pubDate: post.data.date ? new Date(post.data.date) : undefined,
            description: post.data.description,
            link: `/posts/${post.id}/`,
        })),
    });
}
