'use client';

import { motion } from 'framer-motion';

interface SkeletonProps {
  className?: string;
  variant?: 'text' | 'circular' | 'rectangular' | 'rounded';
  width?: string | number;
  height?: string | number;
  animation?: 'pulse' | 'shimmer' | 'none';
}

export function Skeleton({
  className = '',
  variant = 'rectangular',
  width,
  height,
  animation = 'shimmer',
}: SkeletonProps) {
  const baseClasses = 'bg-[var(--bg-tertiary)]';
  
  const variantClasses = {
    text: 'rounded h-4',
    circular: 'rounded-full',
    rectangular: 'rounded-none',
    rounded: 'rounded-2xl',
  };

  const animationClasses = {
    pulse: 'animate-pulse',
    shimmer: 'shimmer',
    none: '',
  };

  const style: React.CSSProperties = {
    width: width,
    height: height,
  };

  return (
    <div
      className={`${baseClasses} ${variantClasses[variant]} ${animationClasses[animation]} ${className}`}
      style={style}
    />
  );
}

export function SkeletonCard() {
  return (
    <div className="p-6 rounded-3xl bg-[var(--bg-card)] border border-[var(--border-primary)]">
      <div className="flex items-center gap-4 mb-6">
        <Skeleton variant="circular" width={48} height={48} />
        <div className="flex-1 space-y-2">
          <Skeleton variant="text" width="60%" height={16} />
          <Skeleton variant="text" width="40%" height={12} />
        </div>
      </div>
      <Skeleton variant="rounded" width="100%" height={120} className="mb-4" />
      <div className="space-y-2">
        <Skeleton variant="text" width="100%" height={12} />
        <Skeleton variant="text" width="80%" height={12} />
      </div>
    </div>
  );
}

export function SkeletonTransaction() {
  return (
    <div className="flex items-center gap-4 p-4 rounded-2xl bg-[var(--bg-card)] border border-[var(--border-primary)]">
      <Skeleton variant="rounded" width={48} height={48} />
      <div className="flex-1 space-y-2">
        <Skeleton variant="text" width="50%" height={14} />
        <Skeleton variant="text" width="30%" height={10} />
      </div>
      <Skeleton variant="text" width={80} height={20} />
    </div>
  );
}

export function SkeletonTable({ rows = 5 }: { rows?: number }) {
  return (
    <div className="overflow-hidden rounded-2xl border border-[var(--border-primary)]">
      {/* Header */}
      <div className="flex gap-4 p-4 bg-[var(--bg-tertiary)]">
        {[...Array(5)].map((_, i) => (
          <Skeleton key={i} variant="text" width={`${15 + i * 5}%`} height={12} />
        ))}
      </div>
      {/* Rows */}
      {[...Array(rows)].map((_, rowIndex) => (
        <div 
          key={rowIndex} 
          className="flex items-center gap-4 p-4 border-t border-[var(--border-secondary)]"
        >
          <Skeleton variant="circular" width={32} height={32} />
          {[...Array(4)].map((_, i) => (
            <Skeleton 
              key={i} 
              variant="text" 
              width={`${20 + Math.random() * 15}%`} 
              height={12} 
            />
          ))}
        </div>
      ))}
    </div>
  );
}

export function SkeletonDashboard() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="space-y-6"
    >
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="space-y-2">
          <Skeleton variant="text" width={200} height={32} />
          <Skeleton variant="text" width={150} height={16} />
        </div>
        <Skeleton variant="rounded" width={120} height={40} />
      </div>

      {/* Balance Card */}
      <div className="p-8 rounded-3xl bg-[var(--bg-card)] border border-[var(--border-primary)]">
        <Skeleton variant="text" width={100} height={14} className="mb-4" />
        <Skeleton variant="text" width={250} height={48} className="mb-6" />
        <div className="flex gap-4">
          <Skeleton variant="rounded" width={120} height={44} />
          <Skeleton variant="rounded" width={120} height={44} />
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[...Array(3)].map((_, i) => (
          <SkeletonCard key={i} />
        ))}
      </div>

      {/* Transactions */}
      <div className="space-y-3">
        <Skeleton variant="text" width={180} height={20} className="mb-4" />
        {[...Array(4)].map((_, i) => (
          <SkeletonTransaction key={i} />
        ))}
      </div>
    </motion.div>
  );
}

