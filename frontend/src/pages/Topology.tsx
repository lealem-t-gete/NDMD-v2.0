import { useEffect, useState } from "react";
import { ReactFlow, Background, Controls, Node, Edge } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { apiFetch } from "../lib/api";

interface Device {
  id: number;
  name: string;
  ip_address: string;
  status: string;
  parent_device_id: number | null;
}

export function Topology() {
  const [nodes, setNodes] = useState<Node[]>([]);
  const [edges, setEdges] = useState<Edge[]>([]);

  useEffect(() => {
    apiFetch<Device[]>("/api/devices").then((devices) => {
      const builtNodes: Node[] = devices.map((d, idx) => ({
        id: String(d.id),
        position: { x: (idx % 3) * 240 + 60, y: Math.floor(idx / 3) * 140 + 40 },
        data: { label: `${d.name} (${d.ip_address}) — ${d.status.toUpperCase()}` },
        style: {
          background: "#0f172a",
          color: "#f8fafc",
          border: `2px solid ${d.status === "online" ? "#10b981" : d.status === "offline" ? "#f43f5e" : "#f59e0b"}`,
          borderRadius: 10,
          padding: 10,
          fontSize: 12,
        },
      }));

      const builtEdges: Edge[] = devices
        .filter((d) => d.parent_device_id != null)
        .map((d) => ({
          id: `e-${d.parent_device_id}-${d.id}`,
          source: String(d.parent_device_id),
          target: String(d.id),
          animated: d.status === "online",
        }));

      setNodes(builtNodes);
      setEdges(builtEdges);
    });
  }, []);

  return (
    <div className="h-[72vh] rounded-xl border border-slate-800 bg-slate-900">
      <ReactFlow nodes={nodes} edges={edges} fitView>
        <Background color="#334155" gap={20} />
        <Controls />
      </ReactFlow>
    </div>
  );
}
