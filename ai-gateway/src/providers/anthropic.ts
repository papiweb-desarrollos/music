import Anthropic from "@anthropic-ai/sdk";
import { config } from "../config.js";
import { ChatMessage, OpenAIChatCompletionLike, OpenAIChatRequestBody } from "../types.js";

function toAnthropicMessages(messages: ChatMessage[]): Anthropic.Messages.MessageParam[] {
  // Anthropic expects no system in the list; system is separate. We will concatenate system messages.
  const systemParts: string[] = [];
  const regular: Anthropic.Messages.MessageParam[] = [];

  for (const m of messages) {
    if (m.role === "system") {
      systemParts.push(m.content);
    } else if (m.role === "user" || m.role === "assistant") {
      regular.push({ role: m.role as any, content: m.content });
    } else if (m.role === "tool") {
      // Inject tool content as user content
      regular.push({ role: "user", content: m.content });
    }
  }

  if (systemParts.length > 0) {
    regular.unshift({ role: "user", content: `System instructions:\n${systemParts.join("\n\n")}` });
  }
  return regular;
}

export async function callAnthropic(body: OpenAIChatRequestBody): Promise<OpenAIChatCompletionLike> {
  const anthropic = new Anthropic({ apiKey: config.anthropic.apiKey });
  const messages = toAnthropicMessages(body.messages);
  const model = body.model.startsWith("anthropic:") ? body.model.split(":", 2)[1] : body.model;

  const response = await anthropic.messages.create({
    model,
    messages,
    temperature: body.temperature,
    max_tokens: body.max_tokens ?? 1024,
  });

  const text = response.content?.map((c) => (c.type === "text" ? c.text : "")).join("") ?? "";

  return {
    id: response.id,
    object: "chat.completion",
    created: Math.floor(Date.now() / 1000),
    model: body.model,
    usage: undefined,
    choices: [
      { index: 0, message: { role: "assistant", content: text }, finish_reason: response.stop_reason ?? "stop" },
    ],
  };
}