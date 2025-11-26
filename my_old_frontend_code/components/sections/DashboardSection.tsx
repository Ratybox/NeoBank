"use client";

import React from "react";
import { motion } from "framer-motion";
import { Trees, TrendingUp, TrendingDown, MapPin, Leaf, BarChart3 } from "lucide-react";
import KPICard from "../ui/KPICard";
import FilterBar from "../ui/FilterBar";
import NationalTrendChart from "../charts/NationalTrendChart";
import WilayaRankingChart from "../charts/WilayaRankingChart";
import RegionDonutChart from "../charts/RegionDonutChart";
import { useForestryStore } from "../../store/forestryStore";
import { SkeletonCard, SkeletonChart } from "../ui/Skeleton";

const DashboardSection = () => {
  const { data, stats, isLoading, selectedYear } = useForestryStore();

  if (isLoading || !stats) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[...Array(4)].map((_, i) => (
            <SkeletonCard key={i} />
          ))}
        </div>
        <SkeletonChart />
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <SkeletonChart />
          <SkeletonChart />
        </div>
      </div>
    );
  }

  const currentYear = selectedYear ?? stats.yearRange.max;
  const currentYearData = data.filter((d) => d.year === currentYear);
  const previousYearData = data.filter((d) => d.year === currentYear - 1);

  const avgNDVI = currentYearData.length > 0 
    ? currentYearData.reduce((sum, d) => sum + d.mean, 0) / currentYearData.length 
    : 0;
  const prevAvgNDVI = previousYearData.length > 0 
    ? previousYearData.reduce((sum, d) => sum + d.mean, 0) / previousYearData.length 
    : 0;
  const ndviTrend = prevAvgNDVI > 0 ? ((avgNDVI - prevAvgNDVI) / prevAvgNDVI) * 100 : 0;

  const maxNDVI = currentYearData.length > 0 ? Math.max(...currentYearData.map((d) => d.mean)) : 0;
  const minNDVI = currentYearData.length > 0 ? Math.min(...currentYearData.map((d) => d.mean)) : 0;

  const topWilaya = currentYearData.find((d) => d.mean === maxNDVI);
  const bottomWilaya = currentYearData.find((d) => d.mean === minNDVI);

  const totalArea = currentYearData.reduce((sum, d) => sum + d.shapeArea, 0) / 1000000000; // km²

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
            Vue Globale
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="mt-1"
            style={{ color: "var(--foreground-muted)" }}
          >
            État de la végétation en Algérie - {selectedYear ?? stats.yearRange.max}
          </motion.p>
        </div>
      </div>

      {/* Filters */}
      <FilterBar stats={stats} />

      {/* KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KPICard
          title="NDVI Moyen National"
          value={avgNDVI}
          icon={Leaf}
          trend={prevAvgNDVI > 0 ? { value: ndviTrend, isPositive: ndviTrend > 0 } : undefined}
          color="green"
          delay={0}
        />
        <KPICard
          title="Wilayas Analysées"
          value={currentYearData.length}
          suffix="wilayas"
          icon={MapPin}
          color="blue"
          delay={0.1}
        />
        <KPICard
          title="NDVI Maximum"
          value={maxNDVI}
          suffix={topWilaya ? `(${topWilaya.wilayaName})` : ""}
          icon={TrendingUp}
          color="green"
          delay={0.2}
        />
        <KPICard
          title="NDVI Minimum"
          value={minNDVI}
          suffix={bottomWilaya ? `(${bottomWilaya.wilayaName})` : ""}
          icon={TrendingDown}
          color="amber"
          delay={0.3}
        />
      </div>

      {/* Charts Row 1 */}
      <NationalTrendChart />

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <WilayaRankingChart year={currentYear} />
        </div>
        <div>
          <RegionDonutChart year={currentYear} />
        </div>
      </div>

      {/* Quick Stats */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
        className="grid grid-cols-1 gap-4 sm:grid-cols-3"
      >
        {[
          {
            label: "Surface Totale Analysée",
            value: `${totalArea.toFixed(0)} km²`,
            icon: <Trees size={20} />,
          },
          {
            label: "Période Couverte",
            value: `${stats.yearRange.min} - ${stats.yearRange.max}`,
            icon: <BarChart3 size={20} />,
          },
          {
            label: "Données Disponibles",
            value: `${stats.totalRecords} enregistrements`,
            icon: <MapPin size={20} />,
          },
        ].map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 + index * 0.1 }}
            className="flex items-center gap-4 rounded-xl p-4"
            style={{
              background: "var(--card)",
              border: "1px solid var(--border)",
            }}
          >
            <div
              className="flex h-10 w-10 items-center justify-center rounded-lg"
              style={{ background: "var(--accent-light)", color: "var(--accent)" }}
            >
              {stat.icon}
            </div>
            <div>
              <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
                {stat.label}
              </p>
              <p className="text-lg font-semibold" style={{ color: "var(--foreground)" }}>
                {stat.value}
              </p>
            </div>
          </motion.div>
        ))}
      </motion.div>
    </motion.div>
  );
};

export default DashboardSection;

