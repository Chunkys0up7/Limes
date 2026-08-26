interface ClientPageProps {
  params: { id: string };
}

export default function ClientDetailPage({ params }: ClientPageProps) {
  return (
    <div>
      <h2 className="font-heading text-2xl font-bold mb-4">
        Client {params.id}
      </h2>
      <div className="grid grid-cols-2 gap-6">
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <h3 className="font-heading text-lg font-semibold mb-3">Holdings</h3>
          <p className="text-sm text-gray-500">
            Portfolio data will be loaded from fixtures.
          </p>
        </div>
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <h3 className="font-heading text-lg font-semibold mb-3">
            Meeting Notes
          </h3>
          <p className="text-sm text-gray-500">
            Last meeting notes will be loaded from fixtures.
          </p>
        </div>
      </div>
    </div>
  );
}
