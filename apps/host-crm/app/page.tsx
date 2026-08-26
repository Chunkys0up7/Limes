import Link from "next/link";

const clients = [
  { id: "4417", name: "Client 4417", segment: "UHNW", rm: "rm.helvetia" },
  { id: "5501", name: "Client 5501", segment: "HNW", rm: "rm.helvetia" },
  { id: "6230", name: "Client 6230", segment: "Institutional", rm: "rm.helvetia" },
];

export default function ClientListPage() {
  return (
    <div>
      <h2 className="font-heading text-2xl font-bold mb-6">Client Portfolio</h2>
      <div className="grid gap-4">
        {clients.map((client) => (
          <Link
            key={client.id}
            href={`/clients/${client.id}`}
            className="block rounded-lg border border-gray-200 bg-white p-4 hover:border-limes-teal transition-colors"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="font-semibold">{client.name}</p>
                <p className="text-sm text-gray-500">
                  {client.segment} &middot; RM: {client.rm}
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
