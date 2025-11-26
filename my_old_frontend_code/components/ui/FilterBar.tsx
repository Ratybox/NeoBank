"use client";

import React from "react";
import { motion } from "framer-motion";
import { Search, X, Filter } from "lucide-react";
import { useForestryStore, ForestryStats } from "../../store/forestryStore";

interface FilterBarProps {
  stats: ForestryStats | null;
}

const FilterBar = ({ stats }: FilterBarProps) => {
  const {
    selectedYear,
    setSelectedYear,
    selectedWilaya,
    setSelectedWilaya,
    selectedRegion,
    setSelectedRegion,
    searchQuery,
    setSearchQuery,
  } = useForestryStore();

  const regions = ["Nord", "Hauts-Plateaux", "Sud"];

  const clearFilters = () => {
    setSelectedYear(stats?.yearRange.max || null);
    setSelectedWilaya(null);
    setSelectedRegion(null);
    setSearchQuery("");
  };

  const hasActiveFilters = selectedWilaya || selectedRegion || searchQuery;

  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex flex-wrap items-center gap-4 rounded-xl p-4"
      style={{
        background: "var(--card)",
        border: "1px solid var(--border)",
      }}
    >
      <div className="flex items-center gap-2">
        <Filter size={18} style={{ color: "var(--foreground-muted)" }} />
        <span className="text-sm font-medium" style={{ color: "var(--foreground-secondary)" }}>
          Filtres
        </span>
      </div>

      {/* Search */}
      <div className="relative flex-1 min-w-[200px]">
        <Search
          size={16}
          className="absolute left-3 top-1/2 -translate-y-1/2"
          style={{ color: "var(--foreground-muted)" }}
        />
        <input
          type="text"
          placeholder="Rechercher une wilaya..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full rounded-lg py-2 pl-9 pr-4 text-sm outline-none transition-all focus:ring-2"
          style={{
            background: "var(--background)",
            border: "1px solid var(--border)",
            color: "var(--foreground)",
          }}
        />
      </div>

      {/* Year Selector */}
      <div className="flex items-center gap-2">
        <label className="text-xs font-medium" style={{ color: "var(--foreground-muted)" }}>
          Année
        </label>
        <select
          value={selectedYear || ""}
          onChange={(e) => setSelectedYear(e.target.value ? parseInt(e.target.value) : null)}
          className="rounded-lg px-3 py-2 text-sm outline-none"
          style={{
            background: "var(--background)",
            border: "1px solid var(--border)",
            color: "var(--foreground)",
          }}
        >
          {stats?.years.map((year) => (
            <option key={year} value={year}>
              {year}
            </option>
          ))}
        </select>
      </div>

      {/* Region Selector */}
      <div className="flex items-center gap-2">
        <label className="text-xs font-medium" style={{ color: "var(--foreground-muted)" }}>
          Région
        </label>
        <select
          value={selectedRegion || ""}
          onChange={(e) => setSelectedRegion(e.target.value || null)}
          className="rounded-lg px-3 py-2 text-sm outline-none"
          style={{
            background: "var(--background)",
            border: "1px solid var(--border)",
            color: "var(--foreground)",
          }}
        >
          <option value="">Toutes</option>
          {regions.map((region) => (
            <option key={region} value={region}>
              {region}
            </option>
          ))}
        </select>
      </div>

      {/* Wilaya Selector */}
      <div className="flex items-center gap-2">
        <label className="text-xs font-medium" style={{ color: "var(--foreground-muted)" }}>
          Wilaya
        </label>
        <select
          value={selectedWilaya || ""}
          onChange={(e) => setSelectedWilaya(e.target.value || null)}
          className="rounded-lg px-3 py-2 text-sm outline-none max-w-[180px]"
          style={{
            background: "var(--background)",
            border: "1px solid var(--border)",
            color: "var(--foreground)",
          }}
        >
          <option value="">Toutes</option>
          {stats?.wilayas.map((wilaya) => (
            <option key={wilaya} value={wilaya}>
              {wilaya}
            </option>
          ))}
        </select>
      </div>

      {/* Clear Filters */}
      {hasActiveFilters && (
        <motion.button
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={clearFilters}
          className="flex items-center gap-1 rounded-lg px-3 py-2 text-sm font-medium transition-colors"
          style={{
            background: "var(--accent-light)",
            color: "var(--accent)",
          }}
        >
          <X size={14} />
          Réinitialiser
        </motion.button>
      )}
    </motion.div>
  );
};

export default FilterBar;

