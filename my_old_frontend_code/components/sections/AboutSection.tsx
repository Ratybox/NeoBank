"use client";

import React from "react";
import { motion } from "framer-motion";
import {
  Trees,
  Database,
  Globe,
  Code,
  ExternalLink,
  Github,
  Leaf,
  BarChart3,
  Map,
  Info,
} from "lucide-react";

const AboutSection = () => {
  const fadeInUp = {
    initial: { opacity: 0, y: 20 },
    animate: { opacity: 1, y: 0 },
  };

  const sources = [
    {
      name: "Global Forest Watch",
      description:
        "Plateforme mondiale de surveillance des forêts fournissant des données sur la couverture forestière et la déforestation.",
      url: "https://www.globalforestwatch.org/",
      icon: <Trees size={24} />,
    },
    {
      name: "Algeria GeoJSON",
      description:
        "Données géographiques des frontières administratives des 58 wilayas algériennes.",
      url: "https://github.com/fr33dz/Algeria-geojson",
      icon: <Map size={24} />,
    },
    {
      name: "NDVI Dataset",
      description:
        "Indice de végétation par différence normalisée calculé à partir d'images satellitaires Landsat/Sentinel.",
      url: "https://earthengine.google.com/",
      icon: <Globe size={24} />,
    },
  ];

  const methodology = [
    {
      step: "1",
      title: "Collecte des données",
      description:
        "Les images satellitaires sont acquises via Google Earth Engine pour chaque wilaya algérienne.",
    },
    {
      step: "2",
      title: "Calcul du NDVI",
      description:
        "L'indice NDVI est calculé selon la formule : (NIR - RED) / (NIR + RED), où NIR est le proche infrarouge.",
    },
    {
      step: "3",
      title: "Agrégation spatiale",
      description:
        "Les valeurs NDVI sont moyennées par wilaya pour obtenir un indicateur représentatif de la végétation.",
    },
    {
      step: "4",
      title: "Analyse temporelle",
      description:
        "Les données sont compilées annuellement pour suivre l'évolution de la couverture végétale.",
    },
  ];

  const technologies = [
    { name: "Next.js 16", icon: "⚛️" },
    { name: "React 19", icon: "🔵" },
    { name: "TypeScript", icon: "📘" },
    { name: "Tailwind CSS", icon: "🎨" },
    { name: "Framer Motion", icon: "✨" },
    { name: "Chart.js", icon: "📊" },
    { name: "Leaflet", icon: "🗺️" },
    { name: "Zustand", icon: "🐻" },
  ];

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="space-y-8"
    >
      {/* Hero */}
      <motion.div
        {...fadeInUp}
        className="relative overflow-hidden rounded-2xl p-8"
        style={{
          background: "linear-gradient(135deg, var(--forest-800), var(--forest-950))",
        }}
      >
        <div className="absolute inset-0 opacity-10">
          <div className="absolute -right-20 -top-20">
            <Leaf size={300} className="text-white" />
          </div>
        </div>

        <div className="relative z-10">
          <div className="flex items-center gap-4 mb-4">
            <div
              className="flex h-16 w-16 items-center justify-center rounded-2xl"
              style={{ background: "rgba(255, 255, 255, 0.1)" }}
            >
              <Trees size={32} className="text-white" />
            </div>
            <div>
              <h1 className="text-4xl font-bold text-white">Tafsut</h1>
              <p className="text-emerald-300">Dashboard de Foresterie • Algérie</p>
            </div>
          </div>

          <p className="text-lg text-emerald-100 max-w-2xl">
            Tafsut est une plateforme de visualisation et d&apos;analyse de la couverture végétale
            en Algérie, utilisant des données satellitaires et l&apos;indice NDVI pour suivre
            l&apos;évolution des forêts et de la végétation à travers les 58 wilayas.
          </p>

          <div className="flex flex-wrap gap-4 mt-6">
            <div className="flex items-center gap-2 rounded-full bg-white/10 px-4 py-2 text-white">
              <Database size={16} />
              <span className="text-sm">Données Open Source</span>
            </div>
            <div className="flex items-center gap-2 rounded-full bg-white/10 px-4 py-2 text-white">
              <BarChart3 size={16} />
              <span className="text-sm">Analyse Temps Réel</span>
            </div>
            <div className="flex items-center gap-2 rounded-full bg-white/10 px-4 py-2 text-white">
              <Map size={16} />
              <span className="text-sm">Cartographie Interactive</span>
            </div>
          </div>
        </div>
      </motion.div>

      {/* What is NDVI */}
      <motion.div
        {...fadeInUp}
        transition={{ delay: 0.1 }}
        className="rounded-2xl p-6"
        style={{
          background: "var(--card)",
          border: "1px solid var(--border)",
        }}
      >
        <div className="flex items-center gap-3 mb-4">
          <Info size={24} style={{ color: "var(--accent)" }} />
          <h2 className="text-xl font-semibold" style={{ color: "var(--foreground)" }}>
            Qu&apos;est-ce que le NDVI ?
          </h2>
        </div>

        <div className="grid gap-6 md:grid-cols-2">
          <div>
            <p className="text-sm leading-relaxed" style={{ color: "var(--foreground-secondary)" }}>
              Le <strong>NDVI (Normalized Difference Vegetation Index)</strong> est un indicateur
              satellitaire qui mesure la densité et la santé de la végétation. Il est calculé à
              partir de la réflectance dans les bandes rouge et proche infrarouge du spectre
              électromagnétique.
            </p>
            <div className="mt-4 p-4 rounded-lg" style={{ background: "var(--background)" }}>
              <code className="text-sm" style={{ color: "var(--accent)" }}>
                NDVI = (NIR - RED) / (NIR + RED)
              </code>
            </div>
          </div>

          <div className="space-y-3">
            <div className="flex items-center gap-3">
              <div className="h-4 w-4 rounded" style={{ background: "#22c55e" }} />
              <div>
                <span className="font-medium" style={{ color: "var(--foreground)" }}>
                  0.6 - 1.0
                </span>
                <span className="text-sm ml-2" style={{ color: "var(--foreground-muted)" }}>
                  Végétation dense (forêts)
                </span>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="h-4 w-4 rounded" style={{ background: "#84cc16" }} />
              <div>
                <span className="font-medium" style={{ color: "var(--foreground)" }}>
                  0.4 - 0.6
                </span>
                <span className="text-sm ml-2" style={{ color: "var(--foreground-muted)" }}>
                  Végétation modérée
                </span>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="h-4 w-4 rounded" style={{ background: "#fbbf24" }} />
              <div>
                <span className="font-medium" style={{ color: "var(--foreground)" }}>
                  0.2 - 0.4
                </span>
                <span className="text-sm ml-2" style={{ color: "var(--foreground-muted)" }}>
                  Steppes, prairies
                </span>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="h-4 w-4 rounded" style={{ background: "#ef4444" }} />
              <div>
                <span className="font-medium" style={{ color: "var(--foreground)" }}>
                  0.0 - 0.2
                </span>
                <span className="text-sm ml-2" style={{ color: "var(--foreground-muted)" }}>
                  Sol nu, désert
                </span>
              </div>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Methodology */}
      <motion.div
        {...fadeInUp}
        transition={{ delay: 0.2 }}
        className="rounded-2xl p-6"
        style={{
          background: "var(--card)",
          border: "1px solid var(--border)",
        }}
      >
        <h2 className="text-xl font-semibold mb-6" style={{ color: "var(--foreground)" }}>
          Méthodologie
        </h2>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {methodology.map((item, index) => (
            <motion.div
              key={item.step}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 + index * 0.1 }}
              className="relative rounded-xl p-4"
              style={{ background: "var(--background)" }}
            >
              <div
                className="absolute -top-3 -left-3 flex h-8 w-8 items-center justify-center rounded-full text-sm font-bold text-white"
                style={{ background: "var(--accent)" }}
              >
                {item.step}
              </div>
              <h3 className="font-medium mt-2 mb-2" style={{ color: "var(--foreground)" }}>
                {item.title}
              </h3>
              <p className="text-xs" style={{ color: "var(--foreground-muted)" }}>
                {item.description}
              </p>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* Data Sources */}
      <motion.div
        {...fadeInUp}
        transition={{ delay: 0.3 }}
        className="rounded-2xl p-6"
        style={{
          background: "var(--card)",
          border: "1px solid var(--border)",
        }}
      >
        <h2 className="text-xl font-semibold mb-6" style={{ color: "var(--foreground)" }}>
          Sources de Données
        </h2>

        <div className="grid gap-4 md:grid-cols-3">
          {sources.map((source, index) => (
            <motion.a
              key={source.name}
              href={source.url}
              target="_blank"
              rel="noopener noreferrer"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 + index * 0.1 }}
              whileHover={{ y: -4 }}
              className="group rounded-xl p-4 transition-all"
              style={{
                background: "var(--background)",
                border: "1px solid var(--border)",
              }}
            >
              <div className="flex items-start justify-between">
                <div
                  className="flex h-12 w-12 items-center justify-center rounded-lg"
                  style={{ background: "var(--accent-light)", color: "var(--accent)" }}
                >
                  {source.icon}
                </div>
                <ExternalLink
                  size={16}
                  className="opacity-0 group-hover:opacity-100 transition-opacity"
                  style={{ color: "var(--foreground-muted)" }}
                />
              </div>
              <h3 className="font-medium mt-4" style={{ color: "var(--foreground)" }}>
                {source.name}
              </h3>
              <p className="text-xs mt-1" style={{ color: "var(--foreground-muted)" }}>
                {source.description}
              </p>
            </motion.a>
          ))}
        </div>
      </motion.div>

      {/* Technologies */}
      <motion.div
        {...fadeInUp}
        transition={{ delay: 0.4 }}
        className="rounded-2xl p-6"
        style={{
          background: "var(--card)",
          border: "1px solid var(--border)",
        }}
      >
        <div className="flex items-center gap-3 mb-6">
          <Code size={24} style={{ color: "var(--accent)" }} />
          <h2 className="text-xl font-semibold" style={{ color: "var(--foreground)" }}>
            Technologies Utilisées
          </h2>
        </div>

        <div className="flex flex-wrap gap-3">
          {technologies.map((tech, index) => (
            <motion.div
              key={tech.name}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.5 + index * 0.05 }}
              className="flex items-center gap-2 rounded-full px-4 py-2"
              style={{
                background: "var(--background)",
                border: "1px solid var(--border)",
              }}
            >
              <span>{tech.icon}</span>
              <span className="text-sm font-medium" style={{ color: "var(--foreground)" }}>
                {tech.name}
              </span>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* Footer */}
      <motion.div
        {...fadeInUp}
        transition={{ delay: 0.5 }}
        className="text-center py-8"
      >
        <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
          Développé avec 💚 pour la préservation des forêts algériennes <br />
          <a
            href="https://radhibadache.com"
            target="_blank"
            rel="noopener noreferrer"
            style={{ color: "var(--accent)" }}
            className="underline hover:text-foreground"
          >
            Radhi Badache
          </a>
        </p>
        <div className="flex justify-center gap-4 mt-4">
          <motion.a
            href="https://github.com"
            target="_blank"
            rel="noopener noreferrer"
            whileHover={{ scale: 1.1 }}
            className="flex h-10 w-10 items-center justify-center rounded-full"
            style={{ background: "var(--background)", border: "1px solid var(--border)" }}
          >
            <Github size={20} style={{ color: "var(--foreground)" }} />
          </motion.a>
        </div>
      </motion.div>
    </motion.div>
  );
};

export default AboutSection;

