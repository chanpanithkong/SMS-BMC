"use client";

export function DashboardSkeleton() {
  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div className="h-10 w-64 rounded-xl skeleton-shimmer" />
        <div className="h-9 w-56 rounded-xl skeleton-shimmer" />
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[0, 1, 2, 3].map((i) => (
          <div key={i} className="h-28 rounded-2xl border border-border skeleton-shimmer" />
        ))}
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <div className="h-72 rounded-2xl border border-border lg:col-span-2 skeleton-shimmer" />
        <div className="h-72 rounded-2xl border border-border skeleton-shimmer" />
      </div>
    </div>
  );
}

export function TableSkeleton({ rows = 6 }: { rows?: number }) {
  return (
    <div className="rounded-2xl border border-border bg-card p-4 space-y-3">
      <div className="h-8 w-56 rounded-lg skeleton-shimmer" />
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="h-10 w-full rounded-lg skeleton-shimmer" />
      ))}
    </div>
  );
}
