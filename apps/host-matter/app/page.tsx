import Link from "next/link";

const matters = [
  {
    id: "M-2026-0412",
    title: "Acquisition Due Diligence — TechCo AG",
    status: "Active",
    wallGroup: "EW-7",
  },
  {
    id: "M-2026-0388",
    title: "Regulatory Filing — FinServ GmbH",
    status: "Active",
    wallGroup: "EW-3",
  },
];

export default function MatterListPage() {
  return (
    <div>
      <h2 className="font-heading text-2xl font-bold mb-6">Matters</h2>
      <div className="grid gap-4">
        {matters.map((matter) => (
          <Link
            key={matter.id}
            href={`/matters/${matter.id}`}
            className="block rounded-lg border border-gray-200 bg-white p-4 hover:border-limes-teal transition-colors"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="font-semibold">{matter.title}</p>
                <p className="text-sm text-gray-500">
                  {matter.id} &middot; {matter.status} &middot; Wall:{" "}
                  {matter.wallGroup}
                </p>
              </div>
              <span className="text-sm text-limes-teal">&rarr;</span>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
