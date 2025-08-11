import { load } from "cheerio";

export interface FetchedPageSummary {
  url: string;
  title?: string;
  description?: string;
  text: string;
}

export async function fetchUrlAndExtract(url: string): Promise<FetchedPageSummary> {
  const res = await fetch(url, { headers: { "user-agent": "ai-gateway/0.1" } });
  const html = await res.text();
  const $ = load(html);
  const title = $("title").first().text().trim() || undefined;
  const description = $('meta[name="description"]').attr("content") || undefined;
  // Remove script/style/nav/footer
  ["script", "style", "noscript", "nav", "footer", "header"].forEach((sel) => $(sel).remove());
  const text = $("body").text().replace(/\s+/g, " ").trim();
  return { url, title, description, text: text.slice(0, 8000) };
}

export function buildToolInjection(pages: FetchedPageSummary[]): string {
  const parts = pages.map((p) => {
    const header = [p.title ? `Title: ${p.title}` : null, p.description ? `Description: ${p.description}` : null]
      .filter(Boolean)
      .join(" | ");
    return `URL: ${p.url}\n${header}\nContent:\n${p.text}`;
  });
  return `Web fetch results (for context only):\n\n${parts.join("\n\n---\n\n")}`;
}