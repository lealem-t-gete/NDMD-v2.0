import { useEffect, useState } from "react";

export interface LiveDeviceUpdate {
  device_id: number;
  name: string;
  ip_address: string;
  status: "online" | "unstable" | "offline" | "unknown";
  latency_ms: number | null;
  packet_loss: number;
  checked_at: string;
}

const WS_URL = import.meta.env.VITE_WS_URL || "ws://localhost:8000/ws/live";

export function useDeviceStream() {
  const [updates, setUpdates] = useState<Record<number, LiveDeviceUpdate>>({});
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    let ws: WebSocket;
    let timer: number;

    const connect = () => {
      ws = new WebSocket(WS_URL);
      ws.onopen = () => setConnected(true);
      ws.onclose = () => {
        setConnected(false);
        timer = window.setTimeout(connect, 3000);
      };
      ws.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data);
          if (payload.type === "batch_update") {
            const next: Record<number, LiveDeviceUpdate> = {};
            for (const d of payload.devices) next[d.device_id] = d;
            setUpdates(next);
          }
        } catch {
          // ignore malformed messages
        }
      };
    };

    connect();
    return () => {
      clearTimeout(timer);
      ws?.close();
    };
  }, []);

  return { updates, connected };
}
