// TODO: parsed JD, evidence, fit breakdown, gaps, runs for this job.
export default async function JobPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <main className="p-8">TODO: job {id}</main>;
}
