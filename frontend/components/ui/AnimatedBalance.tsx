'use client';

import { useEffect, useState, useRef } from 'react';
import { motion, useSpring, useTransform, AnimatePresence } from 'framer-motion';
import { Eye, EyeOff, TrendingUp, TrendingDown } from 'lucide-react';

interface AnimatedBalanceProps {
  amount: number;
  currency?: string;
  label?: string;
  trend?: number;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  showHideToggle?: boolean;
}

export default function AnimatedBalance({
  amount,
  currency = 'EUR',
  label = 'Solde total',
  trend,
  size = 'lg',
  showHideToggle = true,
}: AnimatedBalanceProps) {
  const [isHidden, setIsHidden] = useState(false);
  const [hasAnimated, setHasAnimated] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  const springValue = useSpring(0, {
    stiffness: 100,
    damping: 30,
    mass: 1,
  });

  const displayValue = useTransform(springValue, (latest) => {
    if (isHidden) return '••••••';
    return latest.toLocaleString('fr-FR', {
      style: 'currency',
      currency: currency,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  });

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting && !hasAnimated) {
          springValue.set(amount);
          setHasAnimated(true);
        }
      },
      { threshold: 0.1 }
    );

    if (ref.current) {
      observer.observe(ref.current);
    }

    return () => observer.disconnect();
  }, [amount, hasAnimated, springValue]);

  useEffect(() => {
    if (hasAnimated) {
      springValue.set(amount);
    }
  }, [amount, hasAnimated, springValue]);

  const sizeClasses = {
    sm: 'text-2xl',
    md: 'text-3xl',
    lg: 'text-4xl md:text-5xl',
    xl: 'text-5xl md:text-6xl lg:text-7xl',
  };

  return (
    <div ref={ref} className="relative">
      {/* Label */}
      <div className="flex items-center gap-3 mb-2">
        <span className="text-sm font-medium text-white/50 uppercase tracking-wider">
          {label}
        </span>
        {showHideToggle && (
          <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setIsHidden(!isHidden)}
            className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 transition-colors"
          >
            {isHidden ? (
              <EyeOff size={16} className="text-white/50" />
            ) : (
              <Eye size={16} className="text-white/50" />
            )}
          </motion.button>
        )}
      </div>

      {/* Amount */}
      <div className="flex items-baseline gap-4">
        <motion.span
          className={`font-bold tracking-tight ${sizeClasses[size]} ${
            isHidden ? 'blur-md select-none' : ''
          }`}
          style={{
            background: 'linear-gradient(135deg, #f8fafc 0%, #94a3b8 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            backgroundClip: 'text',
          }}
        >
          <motion.span>{displayValue}</motion.span>
        </motion.span>

        {/* Trend */}
        <AnimatePresence>
          {trend !== undefined && !isHidden && (
            <motion.div
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -10 }}
              className={`flex items-center gap-1 px-2 py-1 rounded-full text-sm font-medium ${
                trend >= 0
                  ? 'bg-emerald-500/10 text-emerald-400'
                  : 'bg-red-500/10 text-red-400'
              }`}
            >
              {trend >= 0 ? (
                <TrendingUp size={14} />
              ) : (
                <TrendingDown size={14} />
              )}
              <span>{Math.abs(trend).toFixed(1)}%</span>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Glow Effect */}
      <div 
        className="absolute -inset-4 -z-10 opacity-30 blur-3xl"
        style={{
          background: 'radial-gradient(circle, rgba(139, 92, 246, 0.3) 0%, transparent 70%)',
        }}
      />
    </div>
  );
}

