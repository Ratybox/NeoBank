"use client";

import React, { useState } from "react";
import { Bar } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronDown, ChevronUp, MapPin } from "lucide-react";
import { useWilayaRanking } from "../../hooks/useForestryData";
import { useForestryStore } from "../../store/forestryStore";

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

interface WilayaRankingChartProps {
  year: number;
}

const WilayaRankingChart = ({ year }: WilayaRankingChartProps) => {
  const ranking = useWilayaRanking(year);
  const { theme, setSelectedWilayaForMap, setActiveSection } = useForestryStore();
  const [showAll, setShowAll] = useState(false);
  const [sortOrder, setSortOrder] = useState<"top" | "bottom">("top");

  const isDark = theme === "dark";

  const sortedData = sortOrder === "top" 
    ? [...ranking].sort((a, b) => b.mean - a.mean)
    : [...ranking].sort((a, b) => a.mean - b.mean);

  const displayData = showAll ? sortedData : sortedData.slice(0, 10);

  const getBarColor = (value: number, maxValue: number) => {
    const ratio = value / maxValue;
    if (ratio > 0.7) return isDark ? "#4ade80" : "#22c55e";
    if (ratio > 0.4) return isDark ? "#fbbf24" : "#f59e0b";
    return isDark ? "#f87171" : "#ef4444";
  };

  const maxValue = Math.max(...displayData.map((d) => d.mean));

  const chartData = {
    labels: displayData.map((d) => d.wilayaName),
    datasets: [
      {
        label: "NDVI Moyen",
        data: displayData.map((d) => d.mean),
        backgroundColor: displayData.map((d) => getBarColor(d.mean, maxValue)),
        borderRadius: 6,
        borderSkipped: false,
      },
    ],
  };

  const options = {
    indexAxis: "y" as const,
    responsive: true,
    maintainAspectRatio: false,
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
        callbacks: {
          label: (context: any) => {
            const x = context.parsed?.x;
            if (x == null) return "";
            return `${context.label || ""}: ${Number(x).toFixed(4)}`;
          },
        },
      },
    },
    scales: {
      x: {
        grid: {
          color: isDark ? "rgba(255, 255, 255, 0.05)" : "rgba(0, 0, 0, 0.05)",
        },
        ticks: {
          color: isDark ? "#86efac" : "#5c7363",
        },
      },
      y: {
        grid: {
          display: false,
        },
        ticks: {
          color: isDark ? "#86efac" : "#5c7363",
          font: {
            size: 11,
          },
        },
      },
    },
    onClick: (_: unknown, elements: { index: number }[]) => {
      if (elements.length > 0) {
        const wilaya = displayData[elements[0].index].wilayaName;
        setSelectedWilayaForMap(wilaya);
        setActiveSection("map");
      }
    },
  };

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
      <div className="mb-4 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h3
            className="text-lg font-semibold"
            style={{ color: "var(--foreground)" }}
          >
            Classement des Wilayas - {year}
          </h3>
          <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
            Par indice NDVI moyen
          </p>
        </div>

        <div className="flex gap-2">
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => setSortOrder(sortOrder === "top" ? "bottom" : "top")}
            className="flex items-center gap-1 rounded-lg px-3 py-2 text-sm font-medium transition-colors"
            style={{
              background: "var(--background)",
              border: "1px solid var(--border)",
              color: "var(--foreground-secondary)",
            }}
          >
            {sortOrder === "top" ? (
              <>
                <ChevronUp size={16} />
                Top 10
              </>
            ) : (
              <>
                <ChevronDown size={16} />
                Bottom 10
              </>
            )}
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => setShowAll(!showAll)}
            className="rounded-lg px-3 py-2 text-sm font-medium transition-colors"
            style={{
              background: showAll ? "var(--accent)" : "var(--background)",
              border: showAll ? "none" : "1px solid var(--border)",
              color: showAll ? "white" : "var(--foreground-secondary)",
            }}
          >
            {showAll ? "Voir moins" : "Voir tout"}
          </motion.button>
        </div>
      </div>

      <AnimatePresence mode="wait">
        <motion.div
          key={`${showAll}-${sortOrder}`}
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="relative"
          style={{ height: showAll ? 1200 : 400 }}
        >
          <Bar data={chartData} options={options} />
        </motion.div>
      </AnimatePresence>

      <div className="mt-4 flex items-center gap-2 text-xs" style={{ color: "var(--foreground-muted)" }}>
        <MapPin size={14} />
        Cliquez sur une barre pour voir la wilaya sur la carte
      </div>
    </motion.div>
  );
};

export default WilayaRankingChart;

