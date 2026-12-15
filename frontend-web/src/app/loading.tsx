export default function Loading() {
  return (
    <div className="mx-auto max-w-7xl p-6 space-y-5">
      <div className="h-44 rounded-3xl skeleton-shimmer" />
      <div className="grid gap-4 md:grid-cols-3">
        {[0, 1, 2].map((i) => (
          <div key={i} className="h-32 rounded-2xl skeleton-shimmer" />
        ))}
      </div>
    </div>
  );
}
