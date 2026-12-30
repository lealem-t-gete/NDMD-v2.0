import { useEffect, useState } from "react";
import { Activity, AlertTriangle, CheckCircle2, Server, WifiOff } from "lucide-react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from "recharts";
import { apiFetch } from "../lib/api";
import { useDeviceStream } from "../hooks/useDeviceStream";
import { StatusBadge } from "../components/StatusBadge";

interface Device {
  id: number;
  name: string;
  ip_address: string;
  location: string | null;
  protocol: string;
  status: string;
  last_latency_ms: number | null;
}

export function Dashboard() {
  const [devices, setDevices] = useState<Device[]>([]);
  const { updates, connected } = useDeviceStream();

  useEffect(() => {
    apiFetch<Device[]>("/api/devices").then(setDevices).catch(console.error);
  }, []);

  const merged = devices.map((d) => {
    const live = updates[d.id];
    return live ? { ...d, status: live.status, last_latency_ms: live.latency_ms } : d;
  });

  const online = merged.filter((d) => d.status === "online").length;
  const unstable = merged.filter((d) => d.status === "unstable").length;
  const offline = merged.filter((d) => d.status === "offline").length;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-white">Live Network Overview</h2>
        <span className={`text-xs font-medium ${connected ? "text-emerald-400" : "text-amber-400"}`}>
          {connected ? "● Live WebSocket Connected" : "○ Reconnecting..."}
        </span>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard icon={<Server className="text-sky-400" />} label="Total Devices" value={merged.length} />
        <KpiCard icon={<CheckCircle2 className="text-emerald-400" />} label="Online" value={online} />
        <KpiCard icon={<AlertTriangle className="text-amber-400" />} label="Unstable" value={unstable} />
        <KpiCard icon={<WifiOff className="text-rose-400" />} label="Offline" value={offline} />
      </div>

      <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
        <h3 className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-300">
          <Activity className="h-4 w-4 text-sky-400" /> Current Device Latency (ms)
        </h3>
        <div className="h-56">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={merged.map((d) => ({ name: d.name, latency: d.last_latency_ms ?? 0 }))}>
              <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
              <YAxis stroke="#94a3b8" fontSize={12} />
              <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#1e293b" }} />
              <Bar dataKey="latency" fill="#38bdf8" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 bg-slate-950/60 text-xs uppercase text-slate-400">
            <tr>
              <th className="px-4 py-3">Device</th>
              <th className="px-4 py-3">IP Address</th>
              <th className="px-4 py-3">Protocol</th>
              <th className="px-4 py-3">Location</th>
              <th className="px-4 py-3">Latency</th>
              <th className="px-4 py-3">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {merged.map((d) => (
              <tr key={d.id} className="hover:bg-slate-800/40">
                <td className="px-4 py-3 font-medium text-white">{d.name}</td>
                <td className="px-4 py-3 font-mono text-slate-300">{d.ip_address}</td>
                <td className="px-4 py-3 uppercase text-slate-400">{d.protocol}</td>
                <td className="px-4 py-3 text-slate-400">{d.location || "—"}</td>
                <td className="px-4 py-3 text-slate-300">{d.last_latency_ms != null ? `${d.last_latency_ms} ms` : "—"}</td>
                <td className="px-4 py-3"><StatusBadge status={d.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function KpiCard({ icon, label, value }: { icon: React.ReactNode; label: string; value: number }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
      <div className="flex items-center justify-between text-slate-400">
        <span className="text-xs font-medium uppercase">{label}</span>
        {icon}
      </div>
      <div className="mt-2 text-3xl font-bold text-white">{value}</div>
    </div>
  );
}
