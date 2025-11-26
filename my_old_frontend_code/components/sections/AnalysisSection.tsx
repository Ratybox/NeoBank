"use client";

import React from "react";
import { motion } from "framer-motion";
import HeatmapChart from "../charts/HeatmapChart";
import RadarComparisonChart from "../charts/RadarComparisonChart";
import WilayaRankingChart from "../charts/WilayaRankingChart";
import NationalTrendChart from "../charts/NationalTrendChart";
import FilterBar from "../ui/FilterBar";
import { useForestryStore } from "../../store/forestryStore";
import { SkeletonChart } from "../ui/Skeleton";

const AnalysisSection = () => {
  const { stats, isLoading, selectedYear } = useForestryStore();

  if (isLoading || !stats) {
    return (
      <div className="space-y-6">
        <div className="h-16 skeleton rounded-xl" />
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <SkeletonChart />
          <SkeletonChart />
        </div>
        <SkeletonChart />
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
            Analyse Avancée
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="mt-1"
            style={{ color: "var(--foreground-muted)" }}
          >
            Explorez les tendances et comparez les wilayas
          </motion.p>
        </div>
      </div>

      {/* Filters */}
      <FilterBar stats={stats} />

      {/* Analysis Intro */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="rounded-xl p-6"
        style={{
          background: "linear-gradient(135deg, rgba(34, 197, 94, 0.1), rgba(21, 128, 61, 0.1))",
          border: "1px solid var(--border)",
        }}
      >
        <div className="flex flex-wrap items-center gap-6">
          <div className="flex-1 min-w-[200px]">
            <h3 className="text-lg font-semibold mb-2" style={{ color: "var(--foreground)" }}>
              📊 Outils d&apos;Analyse
            </h3>
            <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
              Utilisez les graphiques ci-dessous pour analyser les tendances temporelles, 
              comparer les wilayas et identifier les patterns de végétation.
            </p>
          </div>
          <div className="flex gap-4">
            <div className="text-center">
              <p className="text-2xl font-bold" style={{ color: "var(--accent)" }}>
                {stats.years.length}
              </p>
              <p className="text-xs" style={{ color: "var(--foreground-muted)" }}>
                Années
              </p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold" style={{ color: "var(--accent)" }}>
                {stats.wilayas.length}
              </p>
              <p className="text-xs" style={{ color: "var(--foreground-muted)" }}>
                Wilayas
              </p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold" style={{ color: "var(--accent)" }}>
                {stats.totalRecords}
              </p>
              <p className="text-xs" style={{ color: "var(--foreground-muted)" }}>
                Points
              </p>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        {/* Radar Comparison */}
        <RadarComparisonChart />

        {/* Wilaya Ranking */}
        <WilayaRankingChart year={selectedYear ?? stats.yearRange.max} />
      </div>

      {/* National Trend */}
      <NationalTrendChart />

      {/* Heatmap */}
      <HeatmapChart />

      {/* Analysis Tips */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
        className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4"
      >
        {[
          {
            emoji: "🔍",
            title: "Comparaison",
            description: "Sélectionnez jusqu'à 5 wilayas pour les comparer sur le radar",
          },
          {
            emoji: "📈",
            title: "Tendances",
            description: "Cliquez sur les points du graphique pour changer d'année",
          },
          {
            emoji: "🗺️",
            title: "Carte",
            description: "Cliquez sur les barres pour localiser une wilaya sur la carte",
          },
          {
            emoji: "🎯",
            title: "Heatmap",
            description: "La heatmap montre l'évolution temporelle de chaque wilaya",
          },
        ].map((tip, index) => (
          <motion.div
            key={tip.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 + index * 0.1 }}
            className="rounded-xl p-4"
            style={{
              background: "var(--card)",
              border: "1px solid var(--border)",
            }}
          >
            <span className="text-2xl">{tip.emoji}</span>
            <h4 className="font-medium mt-2" style={{ color: "var(--foreground)" }}>
              {tip.title}
            </h4>
            <p className="text-xs mt-1" style={{ color: "var(--foreground-muted)" }}>
              {tip.description}
            </p>
          </motion.div>
        ))}
      </motion.div>
    </motion.div>
  );
};

export default AnalysisSection;

