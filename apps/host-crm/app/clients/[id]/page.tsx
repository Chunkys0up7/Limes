import Link from "next/link";

const CLIENT_DATA: Record<
  string,
  {
    name: string;
    segment: string;
    riskProfile: string;
    kycStatus: string;
    amlRisk: string;
    sanctionsStatus: string;
    totalValue: string;
    ytdReturn: string;
    holdings: { name: string; value: string; weight: string }[];
    lastMeeting: string;
    meetingSummary: string;
  }
> = {
  "4417": {
    name: "Client 4417",
    segment: "UHNW",
    riskProfile: "Balanced",
    kycStatus: "Verified",
    amlRisk: "Low",
    sanctionsStatus: "Clear",
    totalValue: "CHF 4,235,000",
    ytdReturn: "+6.82%",
    holdings: [
      { name: "Roche Holding AG", value: "CHF 211,055", weight: "4.98%" },
      { name: "Nestlé SA", value: "CHF 118,140", weight: "2.79%" },
      { name: "UBS Group AG", value: "CHF 101,150", weight: "2.39%" },
      { name: "Swatch Group AG", value: "CHF 111,120", weight: "2.62%" },
      { name: "Swiss Confederation Bond", value: "CHF 506,250", weight: "11.95%" },
    ],
    lastMeeting: "2026-08-20",
    meetingSummary:
      "Portfolio review — client satisfied with YTD performance. Discussed CHF 200k reallocation from real estate to bonds. Tax planning meeting needed for Q4 property proceeds.",
  },
};

interface ClientPageProps {
  params: { id: string };
}

export default function ClientDetailPage({ params }: ClientPageProps) {
  const client = CLIENT_DATA[params.id];

  if (!client) {
    return (
      <div>
        <Link href="/" className="text-sm text-limes-teal hover:underline">
          &larr; Back to clients
        </Link>
        <h2 className="font-heading text-2xl font-bold mt-4">
          Client {params.id} — No data available
        </h2>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <Link href="/" className="text-sm text-limes-teal hover:underline">
            &larr; Back to clients
          </Link>
          <h2 className="font-heading text-2xl font-bold mt-2">
            {client.name}
          </h2>
          <p className="text-sm text-gray-500">
            {client.segment} · Risk: {client.riskProfile}
          </p>
        </div>
        <div className="flex gap-2">
          <span className="px-2 py-0.5 rounded-full text-xs bg-limes-green/10 text-limes-green font-mono">
            KYC: {client.kycStatus}
          </span>
          <span className="px-2 py-0.5 rounded-full text-xs bg-limes-green/10 text-limes-green font-mono">
            AML: {client.amlRisk}
          </span>
          <span className="px-2 py-0.5 rounded-full text-xs bg-limes-green/10 text-limes-green font-mono">
            Sanctions: {client.sanctionsStatus}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-6">
        {/* Holdings */}
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-heading text-lg font-semibold">Holdings</h3>
            <div className="text-right">
              <p className="text-sm font-semibold">{client.totalValue}</p>
              <p className="text-xs text-limes-green">{client.ytdReturn} YTD</p>
            </div>
          </div>
          <table className="w-full text-sm">
            <thead>
              <tr className="text-gray-500 border-b text-xs">
                <th className="text-left py-1">Name</th>
                <th className="text-right py-1">Value</th>
                <th className="text-right py-1">Weight</th>
              </tr>
            </thead>
            <tbody>
              {client.holdings.map((h, i) => (
                <tr key={i} className="border-b border-gray-50">
                  <td className="py-1.5 text-xs">{h.name}</td>
                  <td className="text-right text-xs">{h.value}</td>
                  <td className="text-right text-xs">{h.weight}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Meeting Notes */}
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <h3 className="font-heading text-lg font-semibold mb-3">
            Meeting Notes
          </h3>
          <p className="text-xs text-gray-400 mb-2">
            Last meeting: {client.lastMeeting}
          </p>
          <p className="text-sm text-gray-600 leading-relaxed">
            {client.meetingSummary}
          </p>
          <div className="mt-3 pt-3 border-t border-gray-100">
            <span className="px-2 py-0.5 rounded-full text-[10px] bg-limes-teal/10 text-limes-teal font-mono">
              Art. 47 Banking Secret
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
