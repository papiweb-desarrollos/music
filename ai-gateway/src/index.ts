import Fastify from "fastify";
import cors from "@fastify/cors";
import { registerOpenAICompatRoutes } from "./routes/openaiCompat.js";
import { config } from "./config.js";

async function main() {
  const app = Fastify({ logger: true });
  await app.register(cors, { origin: true });
  await registerOpenAICompatRoutes(app);

  await app.listen({ port: config.port, host: "0.0.0.0" });
  app.log.info(`AI Gateway listening on http://0.0.0.0:${config.port}`);
}

main().catch((err) => {
  // eslint-disable-next-line no-console
  console.error(err);
  process.exit(1);
});