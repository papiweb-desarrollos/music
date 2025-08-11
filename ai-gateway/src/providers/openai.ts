import OpenAI from "openai";
import { config } from "../config.js";
import { ChatMessage, OpenAIChatCompletionLike, OpenAIChatRequestBody } from "../types.js";

function toOpenAIMessages(messages: ChatMessage[]): OpenAI.ChatCompletionMessageParam[] {
  return messages.map((m) => ({ role: (m.role as any), content: m.content }));
}

export async function callOpenAI(body: OpenAIChatRequestBody): Promise<OpenAIChatCompletionLike> {
  const client = new OpenAI({ apiKey: config.openai.apiKey, baseURL: config.openai.baseUrl });

  const response = await client.chat.completions.create({
    model: body.model,
    messages: toOpenAIMessages(body.messages),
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