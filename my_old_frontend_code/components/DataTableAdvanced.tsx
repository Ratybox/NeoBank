"use client";

import React, { useState, useMemo } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  ChevronUp,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronsLeft,
  ChevronsRight,
  MapPin,
  Search,
  X,
} from "lucide-react";
import { useForestryStore, ForestryRecord } from "../store/forestryStore";

type SortField = keyof ForestryRecord;
type SortOrder = "asc" | "desc";

const DataTableAdvanced = () => {
  const {
    theme,
    filteredData,
    setSelectedWilayaForMap,
    setActiveSection,
  } = useForestryStore();
  
  const data = filteredData();

  const [sortField, setSortField] = useState<SortField>("mean");
  const [sortOrder, setSortOrder] = useState<SortOrder>("desc");
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [localSearch, setLocalSearch] = useState("");

  const filteredAndSortedData = useMemo(() => {
    let result = [...data];

    // Local search filter
    if (localSearch) {
      result = result.filter(
        (row) =>
          row.wilayaName.toLowerCase().includes(localSearch.toLowerCase()) ||
          row.region.toLowerCase().includes(localSearch.toLowerCase()) ||
          row.year.toString().includes(localSearch)
      );
    }

    // Sort
    result.sort((a, b) => {
      const aValue = a[sortField];
      const bValue = b[sortField];

      if (typeof aValue === "string" && typeof bValue === "string") {
        return sortOrder === "asc"
          ? aValue.localeCompare(bValue)
          : bValue.localeCompare(aValue);
      }

      if (typeof aValue === "number" && typeof bValue === "number") {
        return sortOrder === "asc" ? aValue - bValue : bValue - aValue;
      }

      return 0;
    });

    return result;
  }, [data, sortField, sortOrder, localSearch]);

  const totalPages = Math.ceil(filteredAndSortedData.length / pageSize);
  const paginatedData = filteredAndSortedData.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize
  );

  const handleSort = (field: SortField) => {
    if (sortField === field) {
      setSortOrder(sortOrder === "asc" ? "desc" : "asc");
    } else {
      setSortField(field);
      setSortOrder("desc");
    }
  };

  const handleViewOnMap = (wilaya: string) => {
    setSelectedWilayaForMap(wilaya);
    setActiveSection("map");
  };

  const columns: { key: SortField; label: string; width?: string }[] = [
    { key: "wilayaName", label: "Wilaya", width: "150px" },
    { key: "region", label: "Région", width: "120px" },
    { key: "year", label: "Année", width: "80px" },
    { key: "mean", label: "NDVI Moyen", width: "120px" },
    { key: "shapeArea", label: "Surface (km²)", width: "120px" },
  ];

  const getMeanColor = (value: number) => {
    if (value > 0.4) return theme === "dark" ? "#4ade80" : "#22c55e";
    if (value > 0.2) return theme === "dark" ? "#fbbf24" : "#f59e0b";
    return theme === "dark" ? "#f87171" : "#ef4444";
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl overflow-hidden"
      style={{
        background: "var(--card)",
        border: "1px solid var(--border)",
        boxShadow: "var(--shadow-md)",
      }}
    >
      {/* Header */}
      <div
        className="flex flex-wrap items-center justify-between gap-4 p-4 border-b"
        style={{ borderColor: "var(--border)" }}
      >
        <div>
          <h3 className="text-lg font-semibold" style={{ color: "var(--foreground)" }}>
            Données Forestières
          </h3>
          <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
            {filteredAndSortedData.length} enregistrements
          </p>
        </div>

        {/* Search */}
        <div className="relative min-w-[250px]">
          <Search
            size={16}
            className="absolute left-3 top-1/2 -translate-y-1/2"
            style={{ color: "var(--foreground-muted)" }}
          />
          <input
            type="text"
            placeholder="Rechercher..."
            value={localSearch}
            onChange={(e) => {
              setLocalSearch(e.target.value);
              setCurrentPage(1);
            }}
            className="w-full rounded-lg py-2 pl-9 pr-9 text-sm outline-none"
            style={{
              background: "var(--background)",
              border: "1px solid var(--border)",
              color: "var(--foreground)",
            }}
          />
          {localSearch && (
            <button
              onClick={() => setLocalSearch("")}
              className="absolute right-3 top-1/2 -translate-y-1/2"
            >
              <X size={14} style={{ color: "var(--foreground-muted)" }} />
            </button>
          )}
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr style={{ background: "var(--background)" }}>
              {columns.map((col) => (
                <th
                  key={col.key}
                  onClick={() => handleSort(col.key)}
                  className="cursor-pointer px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider transition-colors hover:bg-opacity-80"
                  style={{
                    color: "var(--foreground-muted)",
                    minWidth: col.width,
                  }}
                >
                  <div className="flex items-center gap-1">
                    {col.label}
                    <span className="flex flex-col">
                      <ChevronUp
                        size={12}
                        className={
                          sortField === col.key && sortOrder === "asc"
                            ? "opacity-100"
                            : "opacity-30"
                        }
                      />
                      <ChevronDown
                        size={12}
                        className={`-mt-1 ${
                          sortField === col.key && sortOrder === "desc"
                            ? "opacity-100"
                            : "opacity-30"
                        }`}
                      />
                    </span>
                  </div>
                </th>
              ))}
              <th
                className="px-4 py-3 text-right text-xs font-semibold uppercase tracking-wider"
                style={{ color: "var(--foreground-muted)" }}
              >
                Actions
              </th>
            </tr>
          </thead>
          <tbody>
            <AnimatePresence mode="popLayout">
              {paginatedData.map((row, index) => (
                <motion.tr
                  key={`${row.wilayaCode}-${row.year}`}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0 }}
                  transition={{ delay: index * 0.02 }}
                  whileHover={{ backgroundColor: "var(--card-hover)" }}
                  className="border-b transition-colors"
                  style={{ borderColor: "var(--border)" }}
                >
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <div
                        className="flex h-8 w-8 items-center justify-center rounded-lg text-xs font-semibold"
                        style={{
                          background: "var(--accent-light)",
                          color: "var(--accent)",
                        }}
                      >
                        {row.wilayaCode}
                      </div>
                      <span
                        className="font-medium"
                        style={{ color: "var(--foreground)" }}
                      >
                        {row.wilayaName}
                      </span>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <span
                      className="rounded-full px-2 py-1 text-xs font-medium"
                      style={{
                        background:
                          row.region === "Nord"
                            ? "rgba(34, 197, 94, 0.1)"
                            : row.region === "Hauts-Plateaux"
                            ? "rgba(245, 158, 11, 0.1)"
                            : "rgba(239, 68, 68, 0.1)",
                        color:
                          row.region === "Nord"
                            ? "#22c55e"
                            : row.region === "Hauts-Plateaux"
                            ? "#f59e0b"
                            : "#ef4444",
                      }}
                    >
                      {row.region}
                    </span>
                  </td>
                  <td
                    className="px-4 py-3 text-sm"
                    style={{ color: "var(--foreground-secondary)" }}
                  >
                    {row.year}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <div
                        className="h-2 w-16 rounded-full"
                        style={{ background: "var(--border)" }}
                      >
                        <div
                          className="h-full rounded-full transition-all"
                          style={{
                            width: `${Math.min(row.mean * 100, 100)}%`,
                            background: getMeanColor(row.mean),
                          }}
                        />
                      </div>
                      <span
                        className="text-sm font-medium tabular-nums"
                        style={{ color: getMeanColor(row.mean) }}
                      >
                        {row.mean.toFixed(4)}
                      </span>
                    </div>
                  </td>
                  <td
                    className="px-4 py-3 text-sm tabular-nums"
                    style={{ color: "var(--foreground-secondary)" }}
                  >
                    {(row.shapeArea / 1000000).toFixed(2)}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <motion.button
                      whileHover={{ scale: 1.05 }}
                      whileTap={{ scale: 0.95 }}
                      onClick={() => handleViewOnMap(row.wilayaName)}
                      className="inline-flex items-center gap-1 rounded-lg px-3 py-1.5 text-xs font-medium transition-colors"
                      style={{
                        background: "var(--accent-light)",
                        color: "var(--accent)",
                      }}
                    >
                      <MapPin size={12} />
                      Voir sur carte
                    </motion.button>
                  </td>
                </motion.tr>
              ))}
            </AnimatePresence>
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      <div
        className="flex flex-wrap items-center justify-between gap-4 p-4 border-t"
        style={{ borderColor: "var(--border)" }}
      >
        <div className="flex items-center gap-2">
          <span className="text-sm" style={{ color: "var(--foreground-muted)" }}>
            Lignes par page:
          </span>
          <select
            value={pageSize}
            onChange={(e) => {
              setPageSize(Number(e.target.value));
              setCurrentPage(1);
            }}
            className="rounded-lg px-2 py-1 text-sm"
            style={{
              background: "var(--background)",
              border: "1px solid var(--border)",
              color: "var(--foreground)",
            }}
          >
            {[10, 20, 50, 100].map((size) => (
              <option key={size} value={size}>
                {size}
              </option>
            ))}
          </select>
        </div>

        <div className="flex items-center gap-1">
          <span className="text-sm mr-4" style={{ color: "var(--foreground-muted)" }}>
            Page {currentPage} sur {totalPages}
          </span>

          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setCurrentPage(1)}
            disabled={currentPage === 1}
            className="p-2 rounded-lg disabled:opacity-30"
            style={{ background: "var(--background)" }}
          >
            <ChevronsLeft size={16} style={{ color: "var(--foreground-secondary)" }} />
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setCurrentPage(currentPage - 1)}
            disabled={currentPage === 1}
            className="p-2 rounded-lg disabled:opacity-30"
            style={{ background: "var(--background)" }}
          >
            <ChevronLeft size={16} style={{ color: "var(--foreground-secondary)" }} />
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setCurrentPage(currentPage + 1)}
            disabled={currentPage === totalPages}
            className="p-2 rounded-lg disabled:opacity-30"
            style={{ background: "var(--background)" }}
          >
            <ChevronRight size={16} style={{ color: "var(--foreground-secondary)" }} />
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setCurrentPage(totalPages)}
            disabled={currentPage === totalPages}
            className="p-2 rounded-lg disabled:opacity-30"
            style={{ background: "var(--background)" }}
          >
            <ChevronsRight size={16} style={{ color: "var(--foreground-secondary)" }} />
          </motion.button>
        </div>
      </div>
    </motion.div>
  );
};

export default DataTableAdvanced;

