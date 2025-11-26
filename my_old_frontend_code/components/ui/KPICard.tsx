"use client";

import React, { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { LucideIcon } from "lucide-react";

interface KPICardProps {
  title: string;
  value: number;
  suffix?: string;
  prefix?: string;
  icon: LucideIcon;
  trend?: {
    value: number;
    isPositive: boolean;
  };
  color?: "green" | "amber" | "red" | "blue";
  delay?: number;
}

const colorStyles = {
  green: {
    gradient: "linear-gradient(135deg, #22c55e, #16a34a)",
    light: "rgba(34, 197, 94, 0.1)",
    text: "#22c55e",
  },
  amber: {
    gradient: "linear-gradient(135deg, #f59e0b, #d97706)",
    light: "rgba(245, 158, 11, 0.1)",
    text: "#f59e0b",
  },
  red: {
    gradient: "linear-gradient(135deg, #ef4444, #dc2626)",
    light: "rgba(239, 68, 68, 0.1)",
    text: "#ef4444",
  },
  blue: {
    gradient: "linear-gradient(135deg, #3b82f6, #2563eb)",
    light: "rgba(59, 130, 246, 0.1)",
    text: "#3b82f6",
  },
};

const KPICard = ({
  title,
  value,
  suffix = "",
  prefix = "",
  icon: Icon,
  trend,
  color = "green",
  delay = 0,
}: KPICardProps) => {
  const [displayValue, setDisplayValue] = useState(0);
  const styles = colorStyles[color];

  useEffect(() => {
    const duration = 1000;
    const steps = 60;
    const increment = value / steps;
    let current = 0;

    const timer = setInterval(() => {
      current += increment;
      if (current >= value) {
        setDisplayValue(value);
        clearInterval(timer);
      } else {
        setDisplayValue(current);
      }
    }, duration / steps);

    return () => clearInterval(timer);
  }, [value]);

  const formatValue = (val: number) => {
    if (val >= 1000000) {
      return (val / 1000000).toFixed(2) + "M";
    }
    if (val >= 1000) {
      return (val / 1000).toFixed(1) + "K";
    }
    if (val < 1) {
      return val.toFixed(4);
    }
    return Math.round(val).toLocaleString();
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ delay, duration: 0.4, ease: "easeOut" }}
      whileHover={{ y: -4, boxShadow: "var(--shadow-lg)" }}
      className="group relative overflow-hidden rounded-2xl p-6"
      style={{
        background: "var(--card)",
        border: "1px solid var(--border)",
        boxShadow: "var(--shadow-md)",
      }}
    >
      {/* Background Decoration */}
      <div
        className="absolute -right-8 -top-8 h-32 w-32 rounded-full opacity-20 blur-2xl transition-opacity group-hover:opacity-30"
        style={{ background: styles.gradient }}
      />

      {/* Content */}
      <div className="relative flex items-start justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium" style={{ color: "var(--foreground-muted)" }}>
            {title}
          </p>
          
          <motion.div
            className="mt-2 flex items-baseline gap-1"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: delay + 0.2 }}
          >
            <span className="text-sm" style={{ color: "var(--foreground-muted)" }}>
              {prefix}
            </span>
            <span
              className="text-3xl font-bold tabular-nums"
              style={{ color: "var(--foreground)" }}
            >
              {formatValue(displayValue)}
            </span>
            <span className="text-sm" style={{ color: "var(--foreground-muted)" }}>
              {suffix}
            </span>
          </motion.div>

          {trend && (
            <motion.div
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: delay + 0.3 }}
              className="mt-3 flex items-center gap-1"
            >
              <span
                className={`flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ${
                  trend.isPositive 
                    ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400" 
                    : "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400"
                }`}
              >
                {trend.isPositive ? "↑" : "↓"} {Math.abs(trend.value).toFixed(1)}%
              </span>
              <span className="text-xs" style={{ color: "var(--foreground-muted)" }}>
                vs année précédente
              </span>
            </motion.div>
          )}
        </div>

        {/* Icon */}
        <motion.div
          whileHover={{ scale: 1.1, rotate: 5 }}
          className="flex h-12 w-12 items-center justify-center rounded-xl"
          style={{ background: styles.light }}
        >
          <Icon size={24} style={{ color: styles.text }} />
        </motion.div>
      </div>

      {/* Bottom Gradient Line */}
      <motion.div
        initial={{ scaleX: 0 }}
        animate={{ scaleX: 1 }}
        transition={{ delay: delay + 0.4, duration: 0.6 }}
        className="absolute bottom-0 left-0 h-1 w-full origin-left"
        style={{ background: styles.gradient }}
      />
    </motion.div>
  );
};

export default KPICard;

