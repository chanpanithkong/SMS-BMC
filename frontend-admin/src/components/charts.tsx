"use client";

import {
  Area,
  AreaChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip as RechartsTooltip,
  XAxis,
  YAxis,
} from "recharts";
import { formatMoney } from "@/lib/api";
import { tr } from "@/lib/i18n";

const PIE_COLORS = ["#2563eb", "#059669", "#d97706", "#7c3aed", "#0284c7"];

export function TrendChart({
  data,
}: {
  data: { label: string; invoiced: number; collected: number }[];
}) {
  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="invGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#2563eb" stopOpacity={0.28} />
              <stop offset="95%" stopColor="#2563eb" stopOpacity={0.02} />
            </linearGradient>
            <linearGradient id="colGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#059669" stopOpacity={0.32} />
              <stop offset="95%" stopColor="#059669" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
          <XAxis dataKey="label" tick={{ fontSize: 11, fill: "var(--fg-muted)" }} axisLine={false} tickLine={false} />
          <YAxis tick={{ fontSize: 11, fill: "var(--fg-muted)" }} axisLine={false} tickLine={false} width={54} />
          <RechartsTooltip
            contentStyle={{
              backgroundColor: "var(--card)",
              borderColor: "var(--border)",
              borderRadius: "12px",
              color: "var(--fg)",
              fontSize: "12px",
            }}
            formatter={(val: number, name: string) => [formatMoney(val), tr(name === "invoiced" ? "Invoiced" : "Collected")]}
          />
          <Area type="monotone" dataKey="invoiced" stroke="#2563eb" strokeWidth={2} fill="url(#invGrad)" />
          <Area type="monotone" dataKey="collected" stroke="#059669" strokeWidth={2} fill="url(#colGrad)" />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

export function DonutChart({ data }: { data: { name: string; value: number }[] }) {
  const total = data.reduce((s, d) => s + d.value, 0);
  return (
    <div className="flex flex-col items-center">
      <div className="h-52 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={52} outerRadius={78} paddingAngle={3}>
              {data.map((_, i) => (
                <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
              ))}
            </Pie>
            <RechartsTooltip
              contentStyle={{
                backgroundColor: "var(--card)",
                borderColor: "var(--border)",
                borderRadius: "12px",
                color: "var(--fg)",
                fontSize: "12px",
              }}
              formatter={(v: number) => formatMoney(v)}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div className="mt-2 grid w-full grid-cols-2 gap-2 text-xs">
        {data.map((d, i) => (
          <div key={d.name} className="flex items-center justify-between gap-2 rounded-lg bg-card-muted px-2.5 py-1.5">
            <span className="flex items-center gap-1.5 truncate">
              <span className="h-2 w-2 rounded-full shrink-0" style={{ backgroundColor: PIE_COLORS[i % PIE_COLORS.length] }} />
              <span className="truncate">{d.name}</span>
            </span>
            <span className="font-semibold tabular-nums">
              {total > 0 ? `${Math.round((d.value / total) * 100)}%` : "0%"}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
