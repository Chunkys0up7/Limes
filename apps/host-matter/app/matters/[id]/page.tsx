interface MatterPageProps {
  params: { id: string };
}

export default function MatterDetailPage({ params }: MatterPageProps) {
  return (
    <div>
      <h2 className="font-heading text-2xl font-bold mb-4">
        Matter {params.id}
      </h2>
      <div className="grid grid-cols-2 gap-6">
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <h3 className="font-heading text-lg font-semibold mb-3">
            Data Room
          </h3>
          <p className="text-sm text-gray-500">
            Documents will be loaded from fixtures.
          </p>
        </div>
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <h3 className="font-heading text-lg font-semibold mb-3">
            Privilege Status
          </h3>
          <p className="text-sm text-gray-500">
            Ethical wall and privilege metadata will be loaded from pack config.
          </p>
        </div>
      </div>
    </div>
  );
}
