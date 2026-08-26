import Link from "next/link";
import { EthicalWallBanner } from "@/components/EthicalWallBanner";

const MATTER_DATA: Record<
  string,
  {
    title: string;
    type: string;
    client: string;
    opposing: string;
    wallGroup: string;
    leadPartner: string;
    status: string;
    privilegeStatus: string;
    jurisdiction: string;
    opened: string;
    targetCompletion: string;
    documents: { id: string; title: string; classification: string; date: string }[];
    citations: { reference: string; verified: boolean; date: string }[];
  }
> = {
  "M-2026-0412": {
    title: "Acquisition of TechVentures AG by GlobalCorp Ltd",
    type: "M&A",
    client: "GlobalCorp Ltd",
    opposing: "TechVentures AG shareholders",
    wallGroup: "EW-7",
    leadPartner: "Dr. Stefan Keller",
    status: "Active",
    privilegeStatus: "Active",
    jurisdiction: "CH-ZH",
    opened: "2026-03-01",
    targetCompletion: "2026-09-30",
    documents: [
      { id: "DD-001", title: "Due Diligence Report — Financial Statements 2023-2025", classification: "LawyerPrivilege", date: "2026-04-15" },
      { id: "DD-002", title: "IP Portfolio Assessment", classification: "LawyerPrivilege", date: "2026-05-02" },
      { id: "DD-003", title: "Employment Contract Summary (48 employees)", classification: "LawyerPrivilege", date: "2026-05-20" },
    ],
    citations: [
      { reference: "BGE 142 III 364", verified: true, date: "2026-08-10" },
      { reference: "Art. 620-763 CO", verified: true, date: "2026-08-10" },
      { reference: "FINMA Circular 2008/5", verified: true, date: "2026-08-12" },
      { reference: "BGE 130 II 425", verified: true, date: "2026-08-15" },
    ],
  },
};

const CURRENT_USER = "associate.ew7";
const USER_WALLS: Record<string, string[]> = {
  "associate.ew7": ["EW-7"],
  "associate.other": [],
};

interface MatterPageProps {
  params: { id: string };
}

export default function MatterDetailPage({ params }: MatterPageProps) {
  const matter = MATTER_DATA[params.id];
  const userWalls = USER_WALLS[CURRENT_USER] || [];
  const isAuthorised = matter ? userWalls.includes(matter.wallGroup) : false;

  if (!matter) {
    return (
      <div>
        <Link href="/" className="text-sm text-limes-teal hover:underline">
          &larr; Back to matters
        </Link>
        <h2 className="font-heading text-2xl font-bold mt-4">
          Matter {params.id} — No data available
        </h2>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <Link href="/" className="text-sm text-limes-teal hover:underline">
          &larr; Back to matters
        </Link>
        <h2 className="font-heading text-2xl font-bold mt-2">{matter.title}</h2>
        <p className="text-sm text-gray-500">
          {params.id} · {matter.type} · {matter.status}
        </p>
      </div>

      <EthicalWallBanner
        wallGroup={matter.wallGroup}
        userAuthorised={isAuthorised}
        matterId={params.id}
      />

      {isAuthorised && (
        <>
          {/* Matter Details */}
          <div className="grid grid-cols-3 gap-4">
            <div className="rounded-lg border border-gray-200 bg-white p-4">
              <p className="text-xs text-gray-400">Client</p>
              <p className="text-sm font-semibold">{matter.client}</p>
            </div>
            <div className="rounded-lg border border-gray-200 bg-white p-4">
              <p className="text-xs text-gray-400">Opposing Party</p>
              <p className="text-sm font-semibold">{matter.opposing}</p>
            </div>
            <div className="rounded-lg border border-gray-200 bg-white p-4">
              <p className="text-xs text-gray-400">Lead Partner</p>
              <p className="text-sm font-semibold">{matter.leadPartner}</p>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-6">
            {/* Data Room */}
            <div className="rounded-lg border border-gray-200 bg-white p-4">
              <h3 className="font-heading text-lg font-semibold mb-3">
                Data Room
              </h3>
              <div className="space-y-2">
                {matter.documents.map((doc) => (
                  <div
                    key={doc.id}
                    className="flex items-center justify-between py-1.5 border-b border-gray-50"
                  >
                    <div>
                      <p className="text-xs font-medium">{doc.title}</p>
                      <p className="text-[10px] text-gray-400">
                        {doc.id} · {doc.date}
                      </p>
                    </div>
                    <span className="px-2 py-0.5 rounded-full text-[10px] bg-limes-teal/10 text-limes-teal font-mono">
                      {doc.classification}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Privilege & Citations */}
            <div className="space-y-4">
              <div className="rounded-lg border border-gray-200 bg-white p-4">
                <h3 className="font-heading text-lg font-semibold mb-3">
                  Privilege Status
                </h3>
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div>
                    <span className="text-gray-400">Status</span>
                    <p className="font-semibold text-limes-green">
                      {matter.privilegeStatus}
                    </p>
                  </div>
                  <div>
                    <span className="text-gray-400">Jurisdiction</span>
                    <p className="font-semibold">{matter.jurisdiction}</p>
                  </div>
                  <div>
                    <span className="text-gray-400">Opened</span>
                    <p>{matter.opened}</p>
                  </div>
                  <div>
                    <span className="text-gray-400">Target</span>
                    <p>{matter.targetCompletion}</p>
                  </div>
                </div>
              </div>

              <div className="rounded-lg border border-gray-200 bg-white p-4">
                <h3 className="font-heading text-lg font-semibold mb-3">
                  Verified Citations
                </h3>
                <div className="space-y-1.5">
                  {matter.citations.map((cit, i) => (
                    <div
                      key={i}
                      className="flex items-center gap-2 text-xs py-1 border-b border-gray-50"
                    >
                      <span className="text-limes-green">&#10003;</span>
                      <span className="font-mono">{cit.reference}</span>
                      <span className="text-gray-400 ml-auto">{cit.date}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
