"use client";

import React, { useEffect, useState, useMemo } from "react";
import { MapContainer, TileLayer, GeoJSON, useMap } from "react-leaflet";
import { motion, AnimatePresence } from "framer-motion";
import { X, ZoomIn, ZoomOut, Maximize2, Info } from "lucide-react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { useForestryStore } from "../store/forestryStore";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip);

// GeoJSON type definitions
interface GeoJSONFeature {
  type: "Feature";
  properties: {
    name?: string;
    NAME_1?: string;
    [key: string]: unknown;
  };
  geometry: {
    type: string;
    coordinates: unknown;
  };
}

interface GeoJSONData {
  type: "FeatureCollection";
  features: GeoJSONFeature[];
}

// Map Controls Component
const MapControls = () => {
  const map = useMap();

  return (
    <div className="absolute right-4 top-4 z-[1000] flex flex-col gap-2">
      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        onClick={() => map.zoomIn()}
        className="flex h-10 w-10 items-center justify-center rounded-lg shadow-md"
        style={{ background: "var(--card)", border: "1px solid var(--border)" }}
      >
        <ZoomIn size={18} style={{ color: "var(--foreground)" }} />
      </motion.button>
      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        onClick={() => map.zoomOut()}
        className="flex h-10 w-10 items-center justify-center rounded-lg shadow-md"
        style={{ background: "var(--card)", border: "1px solid var(--border)" }}
      >
        <ZoomOut size={18} style={{ color: "var(--foreground)" }} />
      </motion.button>
      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        onClick={() => map.setView([28.0339, 1.6596], 5)}
        className="flex h-10 w-10 items-center justify-center rounded-lg shadow-md"
        style={{ background: "var(--card)", border: "1px solid var(--border)" }}
      >
        <Maximize2 size={18} style={{ color: "var(--foreground)" }} />
      </motion.button>
    </div>
  );
};

// Focus on selected wilaya
const FocusWilaya = ({ wilayaName, geoData }: { wilayaName: string | null; geoData: GeoJSONData | null }) => {
  const map = useMap();

  useEffect(() => {
    if (!wilayaName || !geoData) return;

    const feature = geoData.features.find(
      (f: GeoJSONFeature) =>
        f.properties?.name?.toLowerCase() === wilayaName.toLowerCase() ||
        f.properties?.NAME_1?.toLowerCase() === wilayaName.toLowerCase()
    );

    if (feature) {
      const layer = L.geoJSON(feature as never);
      const bounds = layer.getBounds();
      map.fitBounds(bounds, { padding: [50, 50] });
    }
  }, [wilayaName, geoData, map]);

  return null;
};

const InteractiveMap = () => {
  const {
    data,
    stats,
    theme,
    selectedYear,
    selectedWilayaForMap,
    setSelectedWilayaForMap,
  } = useForestryStore();

  const [geoData, setGeoData] = useState<GeoJSONData | null>(null);
  const [selectedFeature, setSelectedFeature] = useState<GeoJSONFeature | null>(null);
  const [hoveredWilaya, setHoveredWilaya] = useState<string | null>(null);

  const isDark = theme === "dark";

  // Fetch GeoJSON data
  useEffect(() => {
    fetch("https://raw.githubusercontent.com/fr33dz/Algeria-geojson/master/all-wilayas.geojson")
      .then((res) => res.json())
      .then((data) => setGeoData(data))
      .catch((err) => console.error("Failed to load GeoJSON:", err));
  }, []);

  // Get NDVI value for a wilaya
  const getWilayaNDVI = (wilayaName: string) => {
    const record = data.find(
      (d) =>
        d.wilayaName.toLowerCase() === wilayaName.toLowerCase() &&
        d.year === selectedYear
    );
    return record?.mean || 0;
  };

  // Get color based on NDVI value
  const getColor = (ndvi: number) => {
    if (!stats) return "#gray";
    const { min, max } = stats.meanRange;
    const ratio = (ndvi - min) / (max - min);

    if (ratio > 0.6) return "#22c55e";
    if (ratio > 0.4) return "#84cc16";
    if (ratio > 0.2) return "#fbbf24";
    return "#ef4444";
  };

  // Style for each feature
  const style = (feature: GeoJSONFeature) => {
    const name = feature.properties?.name || feature.properties?.NAME_1 || "";
    const ndvi = getWilayaNDVI(name);
    const isHovered = hoveredWilaya === name;
    const isSelected = selectedWilayaForMap === name;

    return {
      fillColor: getColor(ndvi),
      weight: isSelected ? 3 : isHovered ? 2 : 1,
      opacity: 1,
      color: isSelected ? "#ffffff" : isDark ? "#1f3d2a" : "#d1e7d7",
      fillOpacity: isHovered || isSelected ? 0.9 : 0.7,
    };
  };

  // Event handlers for each feature
  const onEachFeature = (feature: GeoJSONFeature, layer: L.Layer) => {
    const name = feature.properties?.name || feature.properties?.NAME_1 || "";
    const ndvi = getWilayaNDVI(name);

    layer.bindTooltip(
      `<div class="custom-tooltip">
        <strong>${name}</strong><br/>
        NDVI: ${ndvi.toFixed(4)}
      </div>`,
      { sticky: true, className: "custom-tooltip" }
    );

    layer.on({
      mouseover: () => setHoveredWilaya(name),
      mouseout: () => setHoveredWilaya(null),
      click: () => {
        setSelectedFeature(feature);
        setSelectedWilayaForMap(name);
      },
    });
  };

  // Get historical data for selected wilaya
  const selectedWilayaHistory = useMemo(() => {
    if (!selectedWilayaForMap || !stats) return null;

    const wilayaData = data
      .filter((d) => d.wilayaName === selectedWilayaForMap)
      .sort((a, b) => a.year - b.year);

    return {
      years: wilayaData.map((d) => d.year),
      means: wilayaData.map((d) => d.mean),
      currentData: wilayaData.find((d) => d.year === selectedYear),
    };
  }, [selectedWilayaForMap, data, selectedYear, stats]);

  const sparklineData = selectedWilayaHistory
    ? {
        labels: selectedWilayaHistory.years.map(String),
        datasets: [
          {
            data: selectedWilayaHistory.means,
            borderColor: "#22c55e",
            backgroundColor: "rgba(34, 197, 94, 0.1)",
            fill: true,
            tension: 0.4,
            pointRadius: 2,
          },
        ],
      }
    : null;

  const sparklineOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: { legend: { display: false }, tooltip: { enabled: false } },
    scales: {
      x: { display: false },
      y: { display: false },
    },
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="relative rounded-2xl overflow-hidden"
      style={{
        background: "var(--card)",
        border: "1px solid var(--border)",
        boxShadow: "var(--shadow-md)",
      }}
    >
      {/* Header */}
      <div className="p-4 border-b" style={{ borderColor: "var(--border)" }}>
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold" style={{ color: "var(--foreground)" }}>
              Carte Interactive de l&apos;Algérie
            </h3>
            <p className="text-sm" style={{ color: "var(--foreground-muted)" }}>
              NDVI par wilaya - {selectedYear}
            </p>
          </div>
        </div>
      </div>

      {/* Map Container */}
      <div className="relative h-[500px]">
        <MapContainer
          center={[28.0339, 1.6596]}
          zoom={5}
          style={{ height: "100%", width: "100%", background: isDark ? "#0a1510" : "#f0fdf4" }}
          zoomControl={false}
        >
          <TileLayer
            url={
              isDark
                ? "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                : "https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png"
            }
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          />

          {geoData && (
            <GeoJSON
              key={`${selectedYear}-${theme}`}
              data={geoData}
              style={style as any}
              onEachFeature={onEachFeature as any}
            />
          )}

          <MapControls />
          <FocusWilaya wilayaName={selectedWilayaForMap} geoData={geoData} />
        </MapContainer>

        {/* Legend */}
        <div
          className="absolute bottom-4 left-4 z-[1000] rounded-lg p-3"
          style={{
            background: "var(--card)",
            border: "1px solid var(--border)",
            boxShadow: "var(--shadow-md)",
          }}
        >
          <p className="text-xs font-medium mb-2" style={{ color: "var(--foreground-muted)" }}>
            Indice NDVI
          </p>
          <div className="flex items-center gap-2">
            <div className="w-24 h-3 rounded" style={{
              background: "linear-gradient(90deg, #ef4444, #fbbf24, #84cc16, #22c55e)"
            }} />
          </div>
          <div className="flex justify-between text-xs mt-1" style={{ color: "var(--foreground-muted)" }}>
            <span>Faible</span>
            <span>Élevé</span>
          </div>
        </div>
      </div>

      {/* Selected Wilaya Panel */}
      <AnimatePresence>
        {selectedWilayaForMap && selectedWilayaHistory && (
          <motion.div
            initial={{ opacity: 0, x: 100 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 100 }}
            className="absolute right-4 top-20 z-[1000] w-72 rounded-xl overflow-hidden"
            style={{
              background: "var(--card)",
              border: "1px solid var(--border)",
              boxShadow: "var(--shadow-lg)",
            }}
          >
            <div className="p-4">
              <div className="flex items-start justify-between">
                <div>
                  <h4 className="font-semibold" style={{ color: "var(--foreground)" }}>
                    {selectedWilayaForMap}
                  </h4>
                  <p className="text-xs" style={{ color: "var(--foreground-muted)" }}>
                    {selectedWilayaHistory.currentData?.region}
                  </p>
                </div>
                <button
                  onClick={() => setSelectedWilayaForMap(null)}
                  className="p-1 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800"
                >
                  <X size={16} style={{ color: "var(--foreground-muted)" }} />
                </button>
              </div>

              <div className="mt-4 grid grid-cols-2 gap-3">
                <div
                  className="rounded-lg p-2"
                  style={{ background: "var(--background)" }}
                >
                  <p className="text-xs" style={{ color: "var(--foreground-muted)" }}>
                    NDVI {selectedYear}
                  </p>
                  <p
                    className="text-lg font-bold"
                    style={{ color: getColor(selectedWilayaHistory.currentData?.mean || 0) }}
                  >
                    {selectedWilayaHistory.currentData?.mean.toFixed(4) || "N/A"}
                  </p>
                </div>
                <div
                  className="rounded-lg p-2"
                  style={{ background: "var(--background)" }}
                >
                  <p className="text-xs" style={{ color: "var(--foreground-muted)" }}>
                    Surface
                  </p>
                  <p className="text-lg font-bold" style={{ color: "var(--foreground)" }}>
                    {((selectedWilayaHistory.currentData?.shapeArea || 0) / 1000000).toFixed(0)} km²
                  </p>
                </div>
              </div>

              {/* Sparkline */}
              {sparklineData && (
                <div className="mt-4">
                  <p className="text-xs mb-2" style={{ color: "var(--foreground-muted)" }}>
                    Évolution NDVI
                  </p>
                  <div className="h-16">
                    <Line data={sparklineData} options={sparklineOptions} />
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
};

export default InteractiveMap;

