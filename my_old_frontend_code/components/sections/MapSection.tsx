"use client";

import React from "react";
import { motion } from "framer-motion";
import MapWrapper from "../MapWrapper";
import FilterBar from "../ui/FilterBar";
import { useForestryStore } from "../../store/forestryStore";
import { Skeleton } from "../ui/Skeleton";

const MapSection = () => {
  const { stats, isLoading, selectedYear } = useForestryStore();

  if (isLoading || !stats) {
    return (
      <div className="space-y-6">
        <div className="h-16 skeleton rounded-xl" />
        <Skeleton height={600} className="rounded-2xl" />
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="space-y-6"
    >
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <motion.h1
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-3xl font-bold"
            style={{ color: "var(--foreground)" }}
          >
            Carte Interactive
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="mt-1"
            style={{ color: "var(--foreground-muted)" }}
          >
            Visualisez la végétation par wilaya - {selectedYear}
          </motion.p>
        </div>
      </div>

      {/* Filters */}
      <FilterBar stats={stats} />

      {/* Year Slider */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="rounded-xl p-4"
        style={{
          background: "var(--card)",
          border: "1px solid var(--border)",
        }}
      >
        <div className="flex items-center justify-between mb-3">
          <span className="text-sm font-medium" style={{ color: "var(--foreground-secondary)" }}>
            Sélection temporelle
          </span>
          <span
            className="rounded-lg px-3 py-1 text-sm font-semibold"
            style={{ background: "var(--accent-light)", color: "var(--accent)" }}
          >
            {selectedYear}
          </span>
        </div>
        <input
          type="range"
          min={stats.yearRange.min}
          max={stats.yearRange.max}
          value={selectedYear ?? stats.yearRange.max}
          onChange={(e) => useForestryStore.getState().setSelectedYear(parseInt(e.target.value))}
          className="year-slider w-full"
        />
        <div className="flex justify-between mt-2 text-xs" style={{ color: "var(--foreground-muted)" }}>
          <span>{stats.yearRange.min}</span>
          <span>{stats.yearRange.max}</span>
        </div>
      </motion.div>

      {/* Map */}
      <MapWrapper />

      {/* Info Panel */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="grid grid-cols-1 gap-4 sm:grid-cols-3"
      >
        <div
          className="rounded-xl p-4"
          style={{
            background: "var(--card)",
            border: "1px solid var(--border)",
          }}
        >
          <h4 className="font-medium mb-2" style={{ color: "var(--foreground)" }}>
            🟢 Végétation Dense
          </h4>
          <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
            NDVI &gt; 0.6 - Forêts denses, zones très végétalisées
          </p>
        </div>
        <div
          className="rounded-xl p-4"
          style={{
            background: "var(--card)",
            border: "1px solid var(--border)",
          }}
        >
          <h4 className="font-medium mb-2" style={{ color: "var(--foreground)" }}>
            🟡 Végétation Modérée
          </h4>
          <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
            NDVI 0.2-0.6 - Steppes, zones agricoles
          </p>
        </div>
        <div
          className="rounded-xl p-4"
          style={{
            background: "var(--card)",
            border: "1px solid var(--border)",
          }}
        >
          <h4 className="font-medium mb-2" style={{ color: "var(--foreground)" }}>
            🔴 Végétation Faible
          </h4>
          <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
            NDVI &lt; 0.2 - Déserts, zones arides
          </p>
        </div>
      </motion.div>
    </motion.div>
  );
};

export default MapSection;

