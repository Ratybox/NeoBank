"use client";

import React, { useEffect } from "react";
import { AnimatePresence, motion } from "framer-motion";
import Header from "./Header";
import Sidebar from "./Sidebar";
import DashboardSection from "./sections/DashboardSection";
import DataSection from "./sections/DataSection";
import MapSection from "./sections/MapSection";
import AnalysisSection from "./sections/AnalysisSection";
import AboutSection from "./sections/AboutSection";
import { useForestryStore } from "../store/forestryStore";
import { useForestryData } from "../hooks/useForestryData";

const DashboardMain = () => {
  const { activeSection, theme, sidebarOpen } = useForestryStore();
  useForestryData(); // Load data on mount

  // Apply theme to document
  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  const renderSection = () => {
    switch (activeSection) {
      case "dashboard":
        return <DashboardSection />;
      case "data":
        return <DataSection />;
      case "map":
        return <MapSection />;
      case "analysis":
        return <AnalysisSection />;
      case "about":
        return <AboutSection />;
      default:
        return <DashboardSection />;
    }
  };

  const pageVariants = {
    initial: { opacity: 0, x: 20 },
    animate: { opacity: 1, x: 0 },
    exit: { opacity: 0, x: -20 },
  };

  return (
    <div className="flex min-h-screen" style={{ background: "var(--background)" }}>
      {/* Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <div 
        className={`flex flex-1 flex-col min-h-screen w-full transition-all duration-300 ease-in-out ${
          sidebarOpen ? "lg:ml-[280px]" : "lg:ml-[72px]"
        }`}
      >
        {/* Header */}
        <Header />

        {/* Page Content */}
        <main className="flex-1 overflow-y-auto p-6 leaf-pattern">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeSection}
              variants={pageVariants}
              initial="initial"
              animate="animate"
              exit="exit"
              transition={{ duration: 0.3, ease: "easeInOut" }}
              className="mx-auto max-w-7xl"
            >
              {renderSection()}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>
    </div>
  );
};

export default DashboardMain;

