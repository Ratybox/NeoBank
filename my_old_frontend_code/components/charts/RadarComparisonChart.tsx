"use client";

import React from "react";
import { Radar } from "react-chartjs-2";
import {
  Chart as ChartJS,
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend,
} from "chart.js";
import { motion, AnimatePresence } from "framer-motion";
import { X, Plus } from "lucide-react";
import { useForestryStore } from "../../store/forestryStore";

ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip, Legend);

const RadarComparisonChart = () => {
  const {
    data,
    stats,
    theme,
    comparisonWilayas,
    addComparisonWilaya,
    removeComparisonWilaya,
    clearComparisonWilayas,
  } = useForestryStore();

  const isDark = theme === "dark";

  const colors = [
    { bg: "rgba(74, 222, 128, 0.2)", border: "#4ade80" },
    { bg: "rgba(59, 130, 246, 0.2)", border: "#3b82f6" },
    { bg: "rgba(251, 191, 36, 0.2)", border: "#fbbf24" },
    { bg: "rgba(248, 113, 113, 0.2)", border: "#f87171" },
    { bg: "rgba(168, 85, 247, 0.2)", border: "#a855f7" },
  ];

  const getWilayaMetrics = (wilayaName: string) => {
    const wilayaData = data.filter((d) => d.wilayaName === wilayaName);
    if (wilayaData.length === 0) return null;

    const means = wilayaData.map((d) => d.mean);
    const years = wilayaData.map((d) => d.year).sort();

    const avgMean = means.reduce((a, b) => a + b, 0) / means.length;
    const maxMean = Math.max(...means);
    const minMean = Math.min(...means);
    const stability = 1 - (maxMean - minMean) / avgMean;
    
    // Calculate trend (positive slope = improvement)
    const recentMeans = wilayaData.filter((d) => d.year >= years[years.length - 1] - 5);
    const trend = recentMeans.length >= 2
      ? (recentMeans[recentMeans.length - 1].mean - recentMeans[0].mean) / recentMeans[0].mean
      : 0;

    return {
      name: wilayaName,
      avgNDVI: avgMean,
      maxNDVI: maxMean,
      stability: Math.max(0, stability),
      trend: Math.max(-1, Math.min(1, trend + 0.5)), // Normalized 0-1
      coverage: wilayaData.length / (stats?.years.length || 1),
    };
  };

  const chartData = {
    labels: ["NDVI Moyen", "NDVI Max", "Stabilité", "Tendance", "Couverture"],
    datasets: comparisonWilayas.map((wilaya, index) => {
      const metrics = getWilayaMetrics(wilaya);
      if (!metrics) return null;

      const color = colors[index % colors.length];

      return {
        label: wilaya,
        data: [
          metrics.avgNDVI * 2, // Scale for visibility
          metrics.maxNDVI * 2,
          metrics.stability,
          metrics.trend,
          metrics.coverage,
        ],
        backgroundColor: color.bg,
        borderColor: color.border,
        borderWidth: 2,
        pointBackgroundColor: color.border,
        pointBorderColor: isDark ? "#0f1f15" : "#ffffff",
        pointBorderWidth: 2,
        pointRadius: 4,
      };
    }).filter(Boolean),
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      r: {
        beginAtZero: true,
        max: 1,
        ticks: {
          display: false,
        },
        grid: {
          color: isDark ? "rgba(255, 255, 255, 0.1)" : "rgba(0, 0, 0, 0.1)",
        },
        pointLabels: {
          color: isDark ? "#86efac" : "#5c7363",
          font: {
            size: 11,
          },
        },
      },
    },
    plugins: {
      legend: {
        display: false,
      },
      tooltip: {
        backgroundColor: isDark ? "#0f1f15" : "#ffffff",
        titleColor: isDark ? "#dcfce7" : "#166534",
        bodyColor: isDark ? "#bbf7d0" : "#374a3c",
        borderColor: isDark ? "#1f3d2a" : "#d1e7d7",
        borderWidth: 1,
        cornerRadius: 8,
        padding: 12,
      },
    },
  };

  const availableWilayas = stats?.wilayas.filter(
    (w) => !comparisonWilayas.includes(w)
  ) || [];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.3 }}
      className="rounded-2xl p-6"
      style={{
        background: "var(--card)",
        border: "1px solid var(--border)",
        boxShadow: "var(--shadow-md)",
      }}
    >
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h3 className="text-lg font-semibold" style={{ color: "var(--foreground)" }}>
            Comparaison Multi-Wilayas
          </h3>
          <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
            Profil radar sur plusieurs dimensions
          </p>
        </div>

        {comparisonWilayas.length > 0 && (
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={clearComparisonWilayas}
            className="text-sm font-medium px-3 py-1 rounded-lg"
            style={{
              background: "var(--accent-light)",
              color: "var(--accent)",
            }}
          >
            Réinitialiser
          </motion.button>
        )}
      </div>

      {/* Wilaya Selection */}
      <div className="mb-4 flex flex-wrap gap-2">
        <AnimatePresence>
          {comparisonWilayas.map((wilaya, index) => (
            <motion.div
              key={wilaya}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              className="flex items-center gap-1 rounded-full px-3 py-1 text-sm"
              style={{
                background: colors[index % colors.length].bg,
                border: `1px solid ${colors[index % colors.length].border}`,
                color: colors[index % colors.length].border,
              }}
            >
              <span className="h-2 w-2 rounded-full" style={{ background: colors[index % colors.length].border }} />
              {wilaya}
              <button
                onClick={() => removeComparisonWilaya(wilaya)}
                className="ml-1 hover:opacity-70"
              >
                <X size={14} />
              </button>
            </motion.div>
          ))}
        </AnimatePresence>

        {comparisonWilayas.length < 5 && (
          <div className="relative">
            <select
              onChange={(e) => {
                if (e.target.value) {
                  addComparisonWilaya(e.target.value);
                  e.target.value = "";
                }
              }}
              className="appearance-none rounded-full px-3 py-1 text-sm cursor-pointer"
              style={{
                background: "var(--background)",
                border: "1px dashed var(--border)",
                color: "var(--foreground-muted)",
              }}
            >
              <option value="">+ Ajouter une wilaya</option>
              {availableWilayas.map((wilaya) => (
                <option key={wilaya} value={wilaya}>
                  {wilaya}
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* Chart or Empty State */}
      {comparisonWilayas.length > 0 ? (
        <div className="h-[300px]">
          <Radar data={chartData as never} options={options} />
        </div>
      ) : (
        <div
          className="flex h-[300px] flex-col items-center justify-center rounded-xl"
          style={{ background: "var(--background)" }}
        >
          <Plus size={48} style={{ color: "var(--foreground-muted)" }} />
          <p className="mt-4 text-center" style={{ color: "var(--foreground-muted)" }}>
            Sélectionnez jusqu&apos;à 5 wilayas pour les comparer
          </p>
        </div>
      )}

      {/* Legend */}
      {comparisonWilayas.length > 0 && (
        <div className="mt-4 flex flex-wrap justify-center gap-4">
          {comparisonWilayas.map((wilaya, index) => (
            <div key={wilaya} className="flex items-center gap-2">
              <div
                className="h-3 w-3 rounded-full"
                style={{ background: colors[index % colors.length].border }}
              />
              <span className="text-sm" style={{ color: "var(--foreground-secondary)" }}>
                {wilaya}
              </span>
            </div>
          ))}
        </div>
      )}
    </motion.div>
  );
};

export default RadarComparisonChart;

