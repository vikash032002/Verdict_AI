import Link from "next/link";

export default function JudgmentReviewPage({ params }: { params: { id: string } }) {
  return (
    <div className="card">
      <div className="cardHeader"><div className="cardTitle">Judgment {params.id}</div></div>
      <div className="cardBody">
        <p>Open verification workspace for human review.</p>
        <Link className="btn" href={`/judgments/${params.id}/verify`}>Go to Verify</Link>
      </div>
    </div>
  );
}
