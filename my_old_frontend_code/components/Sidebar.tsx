"use client";

import React from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  LayoutDashboard,
  Table2,
  Map,
  BarChart3,
  Info,
  Trees,
  Leaf,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";
import { useForestryStore } from "../store/forestryStore";

interface NavItem {
  id: string;
  title: string;
  icon: React.ReactNode;
  description: string;
}

const navItems: NavItem[] = [
  {
    id: "dashboard",
    title: "Dashboard",
    icon: <LayoutDashboard size={20} />,
    description: "Vue globale",
  },
  {
    id: "data",
    title: "Données",
    icon: <Table2 size={20} />,
    description: "Table complète",
  },
  {
    id: "map",
    title: "Carte",
    icon: <Map size={20} />,
    description: "Carte interactive",
  },
  {
    id: "analysis",
    title: "Analyse",
    icon: <BarChart3 size={20} />,
    description: "Graphiques avancés",
  },
  {
    id: "about",
    title: "À propos",
    icon: <Info size={20} />,
    description: "Méthodologie",
  },
];

const Sidebar = () => {
  const { activeSection, setActiveSection, sidebarOpen, setSidebarOpen } = useForestryStore();

  const sidebarVariants = {
    open: { width: 280, transition: { duration: 0.3, ease: [0.4, 0, 0.2, 1] as const } },
    closed: { width: 72, transition: { duration: 0.3, ease: [0.4, 0, 0.2, 1] as const } },
  };

  const itemVariants = {
    hidden: { opacity: 0, x: -20 },
    visible: (i: number) => ({
      opacity: 1,
      x: 0,
      transition: { delay: i * 0.05, duration: 0.3 },
    }),
  };

  return (
    <>
      {/* Mobile Overlay */}
      <AnimatePresence>
        {sidebarOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setSidebarOpen(false)}
            className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          />
        )}
      </AnimatePresence>

      {/* Sidebar */}
      <motion.aside
        variants={sidebarVariants}
        animate={sidebarOpen ? "open" : "closed"}
        className="fixed left-0 top-0 z-50 flex h-screen flex-col overflow-hidden"
        style={{
          backgroundImage: "var(--sidebar)",
        }}
      >
        {/* Decorative Elements */}
        <div className="pointer-events-none absolute inset-0 overflow-hidden">
          <motion.div
            animate={{ 
              y: [0, -10, 0],
              rotate: [0, 5, 0],
            }}
            transition={{ duration: 8, repeat: Infinity, ease: "easeInOut" }}
            className="absolute -right-10 top-20 opacity-10"
          >
            <Leaf size={120} className="text-white" />
          </motion.div>
          <motion.div
            animate={{ 
              y: [0, 10, 0],
              rotate: [0, -5, 0],
            }}
            transition={{ duration: 10, repeat: Infinity, ease: "easeInOut" }}
            className="absolute -left-8 bottom-40 opacity-10"
          >
            <Trees size={100} className="text-white" />
          </motion.div>
        </div>

        {/* Header */}
        <div className="relative flex h-16 items-center justify-between px-4 border-b border-white/10">
          <AnimatePresence mode="wait">
            {sidebarOpen && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="flex items-center gap-3"
              >
                <div
                  className="flex h-10 w-10 items-center justify-center rounded-xl"
                  style={{
                    background: "linear-gradient(135deg, #4ade80, #22c55e)",
                    boxShadow: "0 0 20px rgba(74, 222, 128, 0.4)",
                  }}
                >
                  <Trees size={22} className="text-white" />
                </div>
                <div className="flex flex-col">
                  <span className="text-lg font-bold text-white">Tafsut</span>
                  <span className="text-xs text-emerald-300/70">v2.0</span>
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {!sidebarOpen && (
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              className="mx-auto flex h-10 w-10 items-center justify-center rounded-xl"
              style={{
                background: "linear-gradient(135deg, #4ade80, #22c55e)",
                boxShadow: "0 0 20px rgba(74, 222, 128, 0.4)",
              }}
            >
              <Trees size={22} className="text-white" />
            </motion.div>
          )}
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-3 py-6">
          <AnimatePresence mode="wait">
            {sidebarOpen && (
              <motion.p
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="mb-4 px-3 text-xs font-medium uppercase tracking-wider"
                style={{ color: "var(--sidebar-text-muted)" }}
              >
                Navigation
              </motion.p>
            )}
          </AnimatePresence>

          <div className="flex flex-col gap-2">
            {navItems.map((item, index) => {
              const isActive = activeSection === item.id;
              
              return (
                <motion.button
                  key={item.id}
                  custom={index}
                  variants={itemVariants}
                  initial="hidden"
                  animate="visible"
                  whileHover={{ scale: 1.02, x: 4 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => setActiveSection(item.id)}
                  className={`relative flex items-center gap-3 rounded-xl px-3 py-3 transition-all ${
                    sidebarOpen ? "justify-start" : "justify-center"
                  }`}
                  style={{
                    background: isActive ? "var(--sidebar-active)" : "transparent",
                    color: isActive ? "var(--sidebar-text)" : "var(--sidebar-text-muted)",
                  }}
                >
                  {/* Active Indicator */}
                  {isActive && (
                    <motion.div
                      layoutId="activeIndicator"
                      className="absolute left-0 top-1/2 h-8 w-1 -translate-y-1/2 rounded-r-full"
                      style={{
                        background: "linear-gradient(180deg, #4ade80, #22c55e)",
                        boxShadow: "0 0 10px #22c55e",
                      }}
                    />
                  )}

                  {/* Icon */}
                  <motion.div
                    whileHover={{ rotate: [0, -10, 10, 0] }}
                    transition={{ duration: 0.4 }}
                    className={`flex h-9 w-9 items-center justify-center rounded-lg transition-colors ${
                      isActive ? "bg-white/10" : ""
                    }`}
                  >
                    {item.icon}
                  </motion.div>

                  {/* Text */}
                  <AnimatePresence mode="wait">
                    {sidebarOpen && (
                      <motion.div
                        initial={{ opacity: 0, width: 0 }}
                        animate={{ opacity: 1, width: "auto" }}
                        exit={{ opacity: 0, width: 0 }}
                        className="flex flex-col items-start overflow-hidden"
                      >
                        <span className="text-sm font-medium whitespace-nowrap">
                          {item.title}
                        </span>
                        <span className="text-xs opacity-60 whitespace-nowrap">
                          {item.description}
                        </span>
                      </motion.div>
                    )}
                  </AnimatePresence>

                  {/* Hover Glow */}
                  <motion.div
                    initial={{ opacity: 0 }}
                    whileHover={{ opacity: 0.2 }}
                    className="absolute inset-0 rounded-xl"
                    style={{
                      background: "linear-gradient(135deg, #4ade80, transparent)",
                    }}
                  />
                </motion.button>
              );
            })}
          </div>
        </nav>

        {/* Toggle Button */}
        <div className="border-t border-white/10 p-3">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="flex w-full items-center justify-center gap-2 rounded-lg py-2 transition-colors hover:bg-white/10"
            style={{ color: "var(--sidebar-text-muted)" }}
          >
            {sidebarOpen ? (
              <>
                <ChevronLeft size={18} />
                <span className="text-sm">Réduire</span>
              </>
            ) : (
              <ChevronRight size={18} />
            )}
          </motion.button>
        </div>

        {/* Stats Footer */}
        <AnimatePresence>
          {sidebarOpen && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              className="border-t border-white/10 p-4"
            >
              <div className="rounded-lg bg-white/5 p-3">
                <div className="flex items-center gap-2 text-xs" style={{ color: "var(--sidebar-text-muted)" }}>
                  <div className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
                  Données mises à jour
                </div>
                <p className="mt-1 text-sm font-medium text-white">
                  58 Wilayas • 2000-2023
                </p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.aside>
    </>
  );
};

export default Sidebar;
