"use client";

import React from "react";
import { motion } from "framer-motion";
import { Download, FileSpreadsheet } from "lucide-react";
import DataTableAdvanced from "../DataTableAdvanced";
import FilterBar from "../ui/FilterBar";
import { useForestryStore } from "../../store/forestryStore";
import { SkeletonTable } from "../ui/Skeleton";

const DataSection = () => {
  const { stats, isLoading, filteredData } = useForestryStore();
  const data = filteredData();

  const handleExportCSV = () => {
    if (data.length === 0) return;

    const headers = ["Wilaya", "Code", "Région", "Année", "NDVI Moyen", "Surface (m²)"];
    const rows = data.map((row) => [
      row.wilayaName,
      row.wilayaCode,
      row.region,
      row.year,
      row.mean,
      row.shapeArea,
    ]);

    const csvContent = [
      headers.join(","),
      ...rows.map((row) => row.join(",")),
    ].join("\n");

    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `tafusut_forestry_data_${new Date().toISOString().split("T")[0]}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  if (isLoading || !stats) {
    return (
      <div className="space-y-6">
        <div className="h-16 skeleton rounded-xl" />
        <SkeletonTable />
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
            Données Forestières
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="mt-1"
            style={{ color: "var(--foreground-muted)" }}
          >
            Explorez les données NDVI pour toutes les wilayas
          </motion.p>
        </div>

        <motion.button
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={handleExportCSV}
          className="flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-medium text-white shadow-md"
          style={{
            background: "linear-gradient(135deg, var(--forest-500), var(--forest-700))",
          }}
        >
          <Download size={18} />
          Exporter CSV
        </motion.button>
      </div>

      {/* Filters */}
      <FilterBar stats={stats} />

      {/* Data Summary */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="flex flex-wrap items-center gap-4"
      >
        <div
          className="flex items-center gap-2 rounded-lg px-4 py-2"
          style={{ background: "var(--accent-light)" }}
        >
          <FileSpreadsheet size={18} style={{ color: "var(--accent)" }} />
          <span className="text-sm font-medium" style={{ color: "var(--accent)" }}>
            {data.length} enregistrements filtrés
          </span>
        </div>
        
        {data.length > 0 && (
          <div className="text-sm" style={{ color: "var(--foreground-muted)" }}>
            NDVI moyen: {(data.reduce((sum, d) => sum + d.mean, 0) / data.length).toFixed(4)}
          </div>
        )}
      </motion.div>

      {/* Data Table */}
      <DataTableAdvanced />
    </motion.div>
  );
};

export default DataSection;

