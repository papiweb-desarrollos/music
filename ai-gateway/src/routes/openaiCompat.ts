import { FastifyInstance } from "fastify";
import { z } from "zod";
import { OpenAIChatRequestBody, OpenAIChatCompletionLike, ChatMessage } from "../types.js";
import { callOpenAI } from "../providers/openai.js";
import { callAnthropic } from "../providers/anthropic.js";
import { callGemini } from "../providers/gemini.js";
import { callDeepSeek } from "../providers/deepseek.js";
import { buildToolInjection, fetchUrlAndExtract } from "../tools/browser.js";

const BodySchema = z.object({
  model: z.string(),
  messages: z
    .array(
      z.object({
        role: z.enum(["system", "user", "assistant", "tool"]).default("user"),
        content: z.string(),
        name: z.string().optional(),
      })
    )
    .min(1),
  temperature: z.number().optional(),
  max_tokens: z.number().optional(),
  top_p: z.number().optional(),
  stream: z.boolean().optional(),
  tools: z.any().optional(),
  tool_choice: z.any().optional(),
});

type Provider = "openai" | "anthropic" | "google" | "deepseek";

function detectProvider(model: string): Provider {
  const lowered = model.toLowerCase();
  if (lowered.startsWith("gpt-") || lowered.startsWith("o1")) return "openai";
  if (lowered.startsWith("claude-") || lowered.startsWith("anthropic:")) return "anthropic";
  if (lowered.startsWith("gemini-") || lowered.startsWith("google:")) return "google";
  if (lowered.startsWith("deepseek-") || lowered.startsWith("deepseek:")) return "deepseek";
  return "openai";
}

function extractUrlsFromText(text: string): string[] {
  const urlRegex = /https?:\/\/[\w.-]+(?:\/[\w\-._~:?#\[\]@!$&'()*+,;=%]*)?/gi;
  return Array.from(new Set(text.match(urlRegex) ?? []));
}

export async function registerOpenAICompatRoutes(app: FastifyInstance) {
  app.post("/v1/chat/completions", async (req, reply) => {
    const toolsQuery = (req.query as any)?.tools as string | undefined;

    const parsed = BodySchema.safeParse(req.body);
    if (!parsed.success) {
      reply.code(400);
      return { error: "invalid_request_error", details: parsed.error.flatten() };
    }

    const body = parsed.data as OpenAIChatRequestBody;

    let messages: ChatMessage[] = body.messages;

    if (toolsQuery?.includes("browser")) {
      const last = messages[messages.length - 1];
      const urls = last?.role === "user" ? extractUrlsFromText(last.content) : [];
      if (urls.length > 0) {
        try {
          const pages = await Promise.all(
            urls.slice(0, 3).map((url) => fetchUrlAndExtract(url))
          );
          const toolContext = buildToolInjection(pages);
          messages = [
            ...messages,
            { role: "tool", content: toolContext },
          ];
        } catch (err) {
          messages = [
            ...messages,
            { role: "tool", content: `Browser tool failed: ${(err as Error).message}` },
          ];
        }
      }
    }

    const provider = detectProvider(body.model);
    let response: OpenAIChatCompletionLike;

    switch (provider) {
      case "openai":
        response = await callOpenAI({ ...body, messages });
        break;
      case "anthropic":
        response = await callAnthropic({ ...body, messages });
        break;
      case "google":
        response = await callGemini({ ...body, messages });
        break;
      case "deepseek":
        response = await callDeepSeek({ ...body, messages });
        break;
      default:
        response = await callOpenAI({ ...body, messages });
    }

    return response;
  });
}