"use client";

import React from "react";
import { Doughnut } from "react-chartjs-2";
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from "chart.js";
import { motion } from "framer-motion";
import { useRegionStats } from "../../hooks/useForestryData";
import { useForestryStore } from "../../store/forestryStore";

ChartJS.register(ArcElement, Tooltip, Legend);

interface RegionDonutChartProps {
  year: number;
}

const RegionDonutChart = ({ year }: RegionDonutChartProps) => {
  const regionStats = useRegionStats(year);
  const { theme } = useForestryStore();

  const isDark = theme === "dark";

  const colors = {
    Nord: isDark ? "#4ade80" : "#22c55e",
    "Hauts-Plateaux": isDark ? "#fbbf24" : "#f59e0b",
    Sud: isDark ? "#f87171" : "#ef4444",
  };

  const chartData = {
    labels: regionStats.map((r) => r.region),
    datasets: [
      {
        data: regionStats.map((r) => r.mean),
        backgroundColor: regionStats.map(
          (r) => colors[r.region as keyof typeof colors]
        ),
        borderColor: isDark ? "#0f1f15" : "#ffffff",
        borderWidth: 3,
        hoverOffset: 10,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    cutout: "65%",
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
          label: (context: { label: string; parsed: number }) =>
            `${context.label}: ${context.parsed.toFixed(4)} NDVI`,
        },
      },
    },
  };

  const totalMean =
    regionStats.reduce((sum, r) => sum + r.mean, 0) / regionStats.length;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.4 }}
      className="rounded-2xl p-6"
      style={{
        background: "var(--card)",
        border: "1px solid var(--border)",
        boxShadow: "var(--shadow-md)",
      }}
    >
      <div className="mb-4">
        <h3
          className="text-lg font-semibold"
          style={{ color: "var(--foreground)" }}
        >
          Répartition par Région
        </h3>
        <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
          NDVI moyen par zone géographique
        </p>
      </div>

      <div className="relative h-[250px] flex items-center justify-center">
        <Doughnut data={chartData} options={options} />
        
        {/* Center Text */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span
            className="text-2xl font-bold"
            style={{ color: "var(--foreground)" }}
          >
            {totalMean.toFixed(3)}
          </span>
          <span
            className="text-xs"
            style={{ color: "var(--foreground-muted)" }}
          >
            NDVI Moyen
          </span>
        </div>
      </div>

      {/* Legend */}
      <div className="mt-4 flex flex-wrap justify-center gap-4">
        {regionStats.map((stat, index) => (
          <motion.div
            key={stat.region}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.5 + index * 0.1 }}
            className="flex items-center gap-2"
          >
            <div
              className="h-3 w-3 rounded-full"
              style={{
                background: colors[stat.region as keyof typeof colors],
              }}
            />
            <div className="flex flex-col">
              <span
                className="text-sm font-medium"
                style={{ color: "var(--foreground)" }}
              >
                {stat.region}
              </span>
              <span
                className="text-xs"
                style={{ color: "var(--foreground-muted)" }}
              >
                {stat.count} wilayas • {stat.mean.toFixed(4)}
              </span>
            </div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
};

export default RegionDonutChart;

