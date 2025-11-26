"use client";

import React from "react";

interface SkeletonProps {
  className?: string;
  variant?: "text" | "circular" | "rectangular";
  width?: string | number;
  height?: string | number;
}

export const Skeleton = ({
  className = "",
  variant = "rectangular",
  width,
  height,
}: SkeletonProps) => {
  const baseStyles = "skeleton animate-pulse";
  
  const variantStyles = {
    text: "rounded",
    circular: "rounded-full",
    rectangular: "rounded-lg",
  };

  return (
    <div
      className={`${baseStyles} ${variantStyles[variant]} ${className}`}
      style={{
        width: width || "100%",
        height: height || (variant === "text" ? "1em" : "100%"),
      }}
    />
  );
};

export const SkeletonCard = () => (
  <div
    className="rounded-2xl p-6"
    style={{ background: "var(--card)", border: "1px solid var(--border)" }}
  >
    <div className="flex justify-between">
      <div className="space-y-3 flex-1">
        <Skeleton width="60%" height={16} />
        <Skeleton width="40%" height={36} />
        <Skeleton width="80%" height={12} />
      </div>
      <Skeleton variant="circular" width={48} height={48} />
    </div>
  </div>
);

export const SkeletonChart = () => (
  <div
    className="rounded-2xl p-6"
    style={{ background: "var(--card)", border: "1px solid var(--border)" }}
  >
    <div className="mb-4 flex justify-between items-center">
      <Skeleton width={150} height={24} />
      <Skeleton width={100} height={32} />
    </div>
    <Skeleton height={300} />
  </div>
);

export const SkeletonTable = () => (
  <div
    className="rounded-2xl overflow-hidden"
    style={{ background: "var(--card)", border: "1px solid var(--border)" }}
  >
    <div className="p-4 border-b" style={{ borderColor: "var(--border)" }}>
      <Skeleton width={200} height={24} />
    </div>
    <div className="divide-y" style={{ borderColor: "var(--border)" }}>
      {[...Array(5)].map((_, i) => (
        <div key={i} className="flex items-center gap-4 p-4">
          <Skeleton width={40} height={40} variant="circular" />
          <div className="flex-1 space-y-2">
            <Skeleton width="30%" height={16} />
            <Skeleton width="60%" height={12} />
          </div>
          <Skeleton width={80} height={24} />
        </div>
      ))}
    </div>
  </div>
);

export default Skeleton;

