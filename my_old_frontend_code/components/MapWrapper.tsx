"use client";

import dynamic from "next/dynamic";
import { Skeleton } from "./ui/Skeleton";

const InteractiveMap = dynamic(() => import("./InteractiveMap"), {
  ssr: false,
  loading: () => (
    <div
      className="rounded-2xl p-6 h-[600px] flex items-center justify-center"
      style={{
        background: "var(--card)",
        border: "1px solid var(--border)",
      }}
    >
      <div className="text-center">
        <div className="animate-spin h-8 w-8 border-4 border-t-transparent rounded-full mx-auto mb-4"
          style={{ borderColor: "var(--accent)", borderTopColor: "transparent" }}
        />
        <p style={{ color: "var(--foreground-muted)" }}>
          Chargement de la carte...
        </p>
      </div>
    </div>
  ),
});

export default InteractiveMap;

