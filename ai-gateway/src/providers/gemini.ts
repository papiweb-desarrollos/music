import { GoogleGenerativeAI } from "@google/generative-ai";
import { config } from "../config.js";
import { ChatMessage, OpenAIChatCompletionLike, OpenAIChatRequestBody } from "../types.js";

function splitModel(model: string): string {
  return model.startsWith("google:") ? model.split(":", 2)[1] : model;
}

function toGeminiHistory(messages: ChatMessage[]) {
  const history = [] as Array<{ role: "user" | "model"; parts: Array<{ text: string }> }>;
  for (const m of messages.slice(0, -1)) {
    if (m.role === "user") history.push({ role: "user", parts: [{ text: m.content }] });
    if (m.role === "assistant") history.push({ role: "model", parts: [{ text: m.content }] });
    if (m.role === "system" || m.role === "tool") history.push({ role: "user", parts: [{ text: m.content }] });
  }
  const last = messages[messages.length - 1];
  const lastUser = last?.role === "user" ? last.content : "";
  return { history, lastUser };
}

export async function callGemini(body: OpenAIChatRequestBody): Promise<OpenAIChatCompletionLike> {
  const genAI = new GoogleGenerativeAI(config.google.apiKey);
  const modelName = splitModel(body.model);
  const { history, lastUser } = toGeminiHistory(body.messages);

  const model = genAI.getGenerativeModel({ model: modelName });
  const chat = model.startChat({ history });
  const result = await chat.sendMessage(lastUser);
  const text = result.response.text();

  return {
    id: `gemini_${Date.now()}`,
    object: "chat.completion",
    created: Math.floor(Date.now() / 1000),
    model: body.model,
    choices: [
      { index: 0, message: { role: "assistant", content: text }, finish_reason: "stop" },
    ],
  };
}