"use client";

import React, { useRef, useEffect, useMemo } from "react";
import { motion } from "framer-motion";
import { useForestryStore } from "../../store/forestryStore";

const HeatmapChart = () => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const { data, stats, theme, setSelectedYear, setSelectedWilaya } = useForestryStore();

  const isDark = theme === "dark";

  const heatmapData = useMemo(() => {
    if (!stats) return { wilayas: [], years: [], values: [] };

    const wilayas = [...new Set(data.map((d) => d.wilayaName))].sort();
    const years = stats.years;

    const values: number[][] = wilayas.map((wilaya) =>
      years.map((year) => {
        const record = data.find((d) => d.wilayaName === wilaya && d.year === year);
        return record ? record.mean : 0;
      })
    );

    return { wilayas, years, values };
  }, [data, stats]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || !stats) return;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const { wilayas, years, values } = heatmapData;
    if (wilayas.length === 0) return;

    const cellWidth = Math.max(20, (canvas.width - 120) / years.length);
    const cellHeight = Math.max(12, (canvas.height - 60) / wilayas.length);

    // Clear canvas
    ctx.fillStyle = isDark ? "#0f1f15" : "#ffffff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Color scale function
    const getColor = (value: number) => {
      const min = stats.meanRange.min;
      const max = stats.meanRange.max;
      const ratio = (value - min) / (max - min);

      // Green to Yellow to Red gradient
      if (ratio > 0.5) {
        const t = (ratio - 0.5) * 2;
        return `rgb(${Math.round(34 + (245 - 34) * (1 - t))}, ${Math.round(
          197 + (158 - 197) * (1 - t)
        )}, ${Math.round(94 + (11 - 94) * (1 - t))})`;
      } else {
        const t = ratio * 2;
        return `rgb(${Math.round(239 + (245 - 239) * t)}, ${Math.round(
          68 + (158 - 68) * t
        )}, ${Math.round(68 + (11 - 68) * t)})`;
      }
    };

    // Draw cells
    values.forEach((row, i) => {
      row.forEach((value, j) => {
        const x = 100 + j * cellWidth;
        const y = 30 + i * cellHeight;

        ctx.fillStyle = value > 0 ? getColor(value) : isDark ? "#1f3d2a" : "#e8f5eb";
        ctx.fillRect(x, y, cellWidth - 1, cellHeight - 1);
      });
    });

    // Draw year labels (top)
    ctx.fillStyle = isDark ? "#86efac" : "#5c7363";
    ctx.font = "10px system-ui";
    ctx.textAlign = "center";
    years.forEach((year, j) => {
      if (j % 3 === 0) {
        ctx.fillText(year.toString(), 100 + j * cellWidth + cellWidth / 2, 20);
      }
    });

    // Draw wilaya labels (left) - simplified for space
    ctx.textAlign = "right";
    wilayas.forEach((wilaya, i) => {
      if (i % 4 === 0) {
        const truncated = wilaya.length > 8 ? wilaya.slice(0, 6) + ".." : wilaya;
        ctx.fillText(truncated, 95, 30 + i * cellHeight + cellHeight / 2 + 3);
      }
    });
  }, [heatmapData, isDark, stats]);

  const handleCanvasClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas || !stats) return;

    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    const { wilayas, years } = heatmapData;
    const cellWidth = (canvas.width - 120) / years.length;
    const cellHeight = (canvas.height - 60) / wilayas.length;

    const yearIndex = Math.floor((x - 100) / cellWidth);
    const wilayaIndex = Math.floor((y - 30) / cellHeight);

    if (yearIndex >= 0 && yearIndex < years.length) {
      setSelectedYear(years[yearIndex]);
    }
    if (wilayaIndex >= 0 && wilayaIndex < wilayas.length) {
      setSelectedWilaya(wilayas[wilayaIndex]);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.5 }}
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
            Heatmap Temporelle
          </h3>
          <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
            Évolution NDVI par wilaya et année
          </p>
        </div>

        {/* Legend */}
        <div className="flex items-center gap-2">
          <span className="text-xs" style={{ color: "var(--foreground-muted)" }}>
            Faible
          </span>
          <div
            className="h-3 w-20 rounded"
            style={{
              background: "linear-gradient(90deg, #ef4444, #f59e0b, #22c55e)",
            }}
          />
          <span className="text-xs" style={{ color: "var(--foreground-muted)" }}>
            Élevé
          </span>
        </div>
      </div>

      <div className="overflow-x-auto">
        <canvas
          ref={canvasRef}
          width={800}
          height={600}
          onClick={handleCanvasClick}
          className="cursor-pointer rounded-lg"
          style={{ maxWidth: "100%", height: "auto" }}
        />
      </div>

      <p className="mt-4 text-xs text-center" style={{ color: "var(--foreground-muted)" }}>
        Cliquez sur une cellule pour sélectionner l&apos;année et la wilaya
      </p>
    </motion.div>
  );
};

export default HeatmapChart;

