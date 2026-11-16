// TODO: live node-by-node view (SSE from /runs/{id}/stream), draft editor, Approve / Skip.
export default async function RunPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <main className="p-8">TODO: run {id}</main>;
}
