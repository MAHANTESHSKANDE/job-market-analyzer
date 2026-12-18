import { useEffect, useState } from "react";
export default function useWebSocket() {
  const [totalJobs, setTotalJobs] =
    useState<number | null>(null);
  const [connected, setConnected] =
    useState(false);
  useEffect(() => {
    let stopped = false;
    let socket: WebSocket | undefined;
    let retry: ReturnType<typeof setTimeout> | undefined;
    function connect() {
      if (stopped) return;
      const baseUrl =
        import.meta.env.VITE_API_URL ||
        "http://127.0.0.1:8000";
      const url = new URL(baseUrl);
      url.protocol =
        url.protocol === "https:" ? "wss:" : "ws:";
      url.pathname = "/ws/jobs";
      socket = new WebSocket(url.toString());
      socket.onopen = () => {
        if (!stopped) setConnected(true);
      };
      socket.onmessage = (event) => {
        if (stopped) return;
        try {
          const data = JSON.parse(event.data);
          if (typeof data.total_jobs === "number") {
            setTotalJobs(data.total_jobs);
          }
        } catch {
          console.error("Invalid WebSocket message");
        }
      };
      socket.onerror = () => {
        socket?.close();
      };
      socket.onclose = () => {
        if (stopped) return;
        setConnected(false);
        retry = setTimeout(connect, 5000);
      };
    }
    connect();
    return () => {
      stopped = true;
      if (retry) clearTimeout(retry);
      socket?.close();
    };
  }, []);
  return { totalJobs, connected };
}
