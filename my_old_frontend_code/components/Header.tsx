"use client";

import React from "react";
import { motion } from "framer-motion";
import { Sun, Moon, Trees, Menu, X } from "lucide-react";
import { useForestryStore } from "../store/forestryStore";

const Header = () => {
  const { theme, toggleTheme, sidebarOpen, setSidebarOpen } = useForestryStore();

  return (
    <motion.header
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.4 }}
      className="sticky top-0 z-50 flex h-16 items-center justify-between border-b px-6"
      style={{
        background: "var(--background-secondary)",
        borderColor: "var(--border)",
      }}
    >
      {/* Left Section */}
      <div className="flex items-center gap-4">
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="flex h-10 w-10 items-center justify-center rounded-lg lg:hidden"
          style={{ background: "var(--card-hover)" }}
        >
          {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
        </motion.button>

        <div className="flex items-center gap-3">
          <motion.div
            animate={{ rotate: [0, 5, -5, 0] }}
            transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
            className="flex h-10 w-10 items-center justify-center rounded-xl"
            style={{
              background: "linear-gradient(135deg, var(--forest-500), var(--forest-700))",
              boxShadow: "var(--shadow-glow)",
            }}
          >
            <Trees size={22} className="text-white" />
          </motion.div>
          
          <div className="flex flex-col">
            <h1 className="text-xl font-bold tracking-tight" style={{ color: "var(--foreground)" }}>
              Tafsut
            </h1>
            <span className="text-xs" style={{ color: "var(--foreground-muted)" }}>
              Forest Monitoring Dashboard
            </span>
          </div>
        </div>
      </div>

      {/* Center Section - Title */}
      <div className="hidden md:block">
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="flex items-center gap-2 rounded-full px-4 py-2"
          style={{
            background: "var(--accent-light)",
            border: "1px solid var(--border)",
          }}
        >
          <span className="text-sm font-medium" style={{ color: "var(--foreground-secondary)" }}>
            🇩🇿 Foresterie & Végétation en Algérie
          </span>
        </motion.div>
      </div>

      {/* Right Section */}
      <div className="flex items-center gap-3">
        {/* Theme Toggle */}
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={toggleTheme}
          className="relative flex h-10 w-20 items-center rounded-full p-1 transition-colors"
          style={{
            background: theme === "dark" 
              ? "linear-gradient(90deg, var(--forest-800), var(--forest-950))" 
              : "linear-gradient(90deg, var(--forest-100), var(--forest-200))",
            border: "1px solid var(--border)",
          }}
        >
          <motion.div
            layout
            transition={{ type: "spring", stiffness: 500, damping: 30 }}
            className="flex h-8 w-8 items-center justify-center rounded-full shadow-md"
            style={{
              background: theme === "dark" ? "var(--forest-600)" : "var(--background)",
              marginLeft: theme === "dark" ? "auto" : "0",
            }}
          >
            {theme === "dark" ? (
              <Moon size={16} className="text-white" />
            ) : (
              <Sun size={16} style={{ color: "var(--forest-600)" }} />
            )}
          </motion.div>
        </motion.button>

        {/* User Avatar Placeholder */}
        <motion.div
          whileHover={{ scale: 1.05 }}
          className="hidden h-10 w-10 items-center justify-center rounded-full text-sm font-semibold sm:flex"
          style={{
            background: "linear-gradient(135deg, var(--forest-400), var(--forest-600))",
            color: "white",
          }}
        >
          DZ
        </motion.div>
      </div>
    </motion.header>
  );
};

export default Header;

