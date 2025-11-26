"use client";

import React from "react";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from "chart.js";
import { motion } from "framer-motion";
import { useNationalAverage } from "../../hooks/useForestryData";
import { useForestryStore } from "../../store/forestryStore";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

const NationalTrendChart = () => {
  const nationalAverage = useNationalAverage();
  const { theme, selectedYear, setSelectedYear } = useForestryStore();

  const isDark = theme === "dark";

  const chartData = {
    labels: nationalAverage.map((d) => d.year.toString()),
    datasets: [
      {
        label: "NDVI Moyen National",
        data: nationalAverage.map((d) => d.mean),
        fill: true,
        borderColor: isDark ? "#4ade80" : "#22c55e",
        backgroundColor: isDark
          ? "rgba(74, 222, 128, 0.1)"
          : "rgba(34, 197, 94, 0.1)",
        borderWidth: 3,
        pointRadius: 4,
        pointBackgroundColor: isDark ? "#4ade80" : "#22c55e",
        pointBorderColor: isDark ? "#0a1510" : "#ffffff",
        pointBorderWidth: 2,
        pointHoverRadius: 8,
        pointHoverBackgroundColor: isDark ? "#22c55e" : "#16a34a",
        tension: 0.4,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      intersect: false,
      mode: "index" as const,
    },
    onClick: (_: unknown, elements: { index: number }[]) => {
      if (elements.length > 0) {
        const year = nationalAverage[elements[0].index].year;
        setSelectedYear(year);
      }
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
        displayColors: false,
        callbacks: {
          title: (context: any[]) => `Année ${context[0]?.label || ""}`,
          label: (context: any) => {
            const y = context.parsed?.y;
            if (y == null) return "";
            return `NDVI Moyen: ${Number(y).toFixed(4)}`;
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
          font: {
            size: 11,
          },
        },
      },
      y: {
        grid: {
          color: isDark ? "rgba(255, 255, 255, 0.05)" : "rgba(0, 0, 0, 0.05)",
        },
        ticks: {
          color: isDark ? "#86efac" : "#5c7363",
          font: {
            size: 11,
          },
          callback: (value: number | string) => {
            const numValue = typeof value === 'string' ? parseFloat(value) : value;
            return numValue.toFixed(3);
          },
        },
      },
    },
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.2 }}
      className="rounded-2xl p-6"
      style={{
        background: "var(--card)",
        border: "1px solid var(--border)",
        boxShadow: "var(--shadow-md)",
      }}
    >
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h3
            className="text-lg font-semibold"
            style={{ color: "var(--foreground)" }}
          >
            Évolution du NDVI National
          </h3>
          <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
            Indice de végétation normalisé moyen
          </p>
        </div>
        {selectedYear && (
          <div
            className="rounded-lg px-3 py-1 text-sm font-medium"
            style={{
              background: "var(--accent-light)",
              color: "var(--accent)",
            }}
          >
            Année sélectionnée: {selectedYear}
          </div>
        )}
      </div>

      <div className="h-[300px]">
        <Line data={chartData} options={options} />
      </div>

      <p
        className="mt-4 text-xs text-center"
        style={{ color: "var(--foreground-muted)" }}
      >
        Cliquez sur un point pour sélectionner l&apos;année
      </p>
    </motion.div>
  );
};

export default NationalTrendChart;

