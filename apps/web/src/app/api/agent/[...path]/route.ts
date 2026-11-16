// TODO: proxy requests to process.env.AGENT_API_URL so the browser never talks to the
// agent API directly (keeps secrets server-side). Remember SSE passthrough for /runs/{id}/stream.
export async function GET() {
  return new Response("Not implemented", { status: 501 });
}
