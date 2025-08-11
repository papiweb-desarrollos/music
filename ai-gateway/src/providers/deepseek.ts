import OpenAI from "openai";
import { config } from "../config.js";
import { OpenAIChatCompletionLike, OpenAIChatRequestBody, ChatMessage } from "../types.js";

export async function callDeepSeek(body: OpenAIChatRequestBody): Promise<OpenAIChatCompletionLike> {
  const client = new OpenAI({ apiKey: config.deepseek.apiKey, baseURL: config.deepseek.baseUrl });
  const model = body.model.startsWith("deepseek:") ? body.model.split(":", 2)[1] : body.model;

  const response = await client.chat.completions.create({
    model,
    messages: body.messages.map((m: ChatMessage) => ({ role: m.role as any, content: m.content })),
    temperature: body.temperature,
    max_tokens: body.max_tokens,
    top_p: body.top_p,
    stream: false,
  });

  const choice = response.choices[0];
  return {
    id: response.id,
    object: "chat.completion",
    created: Math.floor(Date.now() / 1000),
    model: body.model,
    usage: response.usage ?? undefined,
    choices: [
      {
        index: 0,
        message: { role: "assistant", content: choice.message?.content ?? "" },
        finish_reason: (choice.finish_reason as any) ?? "stop",
      },
    ],
  };
}