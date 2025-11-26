'use client';

import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Activity, Server, Cpu, HardDrive, Wifi, AlertTriangle, CheckCircle, Clock } from 'lucide-react';

export default function MonitoringPage() {
  const [metrics, setMetrics] = useState({
    cpu: 23,
    memory: 67,
    disk: 45,
    network: 12,
    uptime: 99.99,
    requests: 1234,
    errors: 2,
    latency: 45,
  });

  useEffect(() => {
    // Simulate real-time updates
    const interval = setInterval(() => {
      setMetrics(prev => ({
        ...prev,
        cpu: Math.min(100, Math.max(10, prev.cpu + (Math.random() - 0.5) * 10)),
        memory: Math.min(100, Math.max(30, prev.memory + (Math.random() - 0.5) * 5)),
        network: Math.min(100, Math.max(5, prev.network + (Math.random() - 0.5) * 8)),
        requests: prev.requests + Math.floor(Math.random() * 10),
        latency: Math.min(200, Math.max(20, prev.latency + (Math.random() - 0.5) * 20)),
      }));
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  const getStatusColor = (value: number, thresholds: { warning: number; danger: number }) => {
    if (value >= thresholds.danger) return 'rose';
    if (value >= thresholds.warning) return 'amber';
    return 'emerald';
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center justify-between"
      >
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <Activity className="text-violet-400" size={32} />
            Monitoring
          </h1>
          <p className="text-white/50 mt-1">Surveillance du système en temps réel</p>
        </div>
        <div className="flex items-center gap-2 px-4 py-2 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          <span className="text-sm font-medium text-emerald-400">Système opérationnel</span>
        </div>
      </motion.div>

      {/* System Status */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'CPU', value: metrics.cpu, icon: <Cpu size={20} />, unit: '%', thresholds: { warning: 70, danger: 90 } },
          { label: 'Mémoire', value: metrics.memory, icon: <Server size={20} />, unit: '%', thresholds: { warning: 80, danger: 95 } },
          { label: 'Disque', value: metrics.disk, icon: <HardDrive size={20} />, unit: '%', thresholds: { warning: 80, danger: 95 } },
          { label: 'Réseau', value: metrics.network, icon: <Wifi size={20} />, unit: '%', thresholds: { warning: 50, danger: 80 } },
        ].map((metric, index) => {
          const color = getStatusColor(metric.value, metric.thresholds);
          return (
            <motion.div
              key={metric.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className="bento-item"
            >
              <div className="flex items-center justify-between mb-4">
                <div className={`p-2 rounded-xl bg-${color}-500/10`}>
                  <div className={`text-${color}-400`}>{metric.icon}</div>
                </div>
                <span className={`text-2xl font-bold text-${color}-400`}>
                  {metric.value.toFixed(0)}{metric.unit}
                </span>
              </div>
              <p className="text-sm text-white/40 mb-2">{metric.label}</p>
              <div className="progress-bar">
                <motion.div
                  animate={{ width: `${metric.value}%` }}
                  transition={{ duration: 0.5 }}
                  className={`progress-bar-fill bg-${color}-500`}
                />
              </div>
            </motion.div>
          );
        })}
      </div>

      {/* Performance Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="bento-item"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 rounded-xl bg-emerald-500/10">
              <CheckCircle size={20} className="text-emerald-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">{metrics.uptime}%</p>
              <p className="text-sm text-white/40">Uptime</p>
            </div>
          </div>
          <div className="h-2 rounded-full bg-[var(--bg-tertiary)] overflow-hidden">
            <motion.div
              className="h-full bg-emerald-500 rounded-full"
              animate={{ width: `${metrics.uptime}%` }}
            />
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="bento-item"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 rounded-xl bg-blue-500/10">
              <Activity size={20} className="text-blue-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">{metrics.requests.toLocaleString()}</p>
              <p className="text-sm text-white/40">Requêtes/heure</p>
            </div>
          </div>
          <p className="text-xs text-emerald-400">+12% vs heure précédente</p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="bento-item"
        >
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 rounded-xl bg-violet-500/10">
              <Clock size={20} className="text-violet-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">{metrics.latency.toFixed(0)}ms</p>
              <p className="text-sm text-white/40">Latence moyenne</p>
            </div>
          </div>
          <p className="text-xs text-white/40">Temps de réponse API</p>
        </motion.div>
      </div>

      {/* Services Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.6 }}
        className="bento-item"
      >
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Server size={20} className="text-violet-400" />
          État des services
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { name: 'API Backend', status: 'online' },
            { name: 'Base de données', status: 'online' },
            { name: 'Redis Cache', status: 'online' },
            { name: 'Service Email', status: 'warning' },
          ].map((service, index) => (
            <motion.div
              key={service.name}
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.7 + index * 0.1 }}
              className={`p-4 rounded-xl ${
                service.status === 'online' 
                  ? 'bg-emerald-500/10 border border-emerald-500/20'
                  : service.status === 'warning'
                  ? 'bg-amber-500/10 border border-amber-500/20'
                  : 'bg-rose-500/10 border border-rose-500/20'
              }`}
            >
              <div className="flex items-center gap-3">
                <span className={`w-3 h-3 rounded-full ${
                  service.status === 'online' ? 'bg-emerald-400' :
                  service.status === 'warning' ? 'bg-amber-400' : 'bg-rose-400'
                } ${service.status === 'online' ? 'animate-pulse' : ''}`} />
                <div>
                  <p className="font-medium text-white">{service.name}</p>
                  <p className={`text-xs ${
                    service.status === 'online' ? 'text-emerald-400' :
                    service.status === 'warning' ? 'text-amber-400' : 'text-rose-400'
                  }`}>
                    {service.status === 'online' ? 'Opérationnel' : 
                     service.status === 'warning' ? 'Dégradé' : 'Hors ligne'}
                  </p>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* Alerts */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.8 }}
        className="bento-item bg-gradient-to-br from-amber-500/10 to-orange-500/10 border-amber-500/20"
      >
        <div className="flex items-start gap-4">
          <div className="p-2 rounded-xl bg-amber-500/20">
            <AlertTriangle size={20} className="text-amber-400" />
          </div>
          <div>
            <h3 className="font-semibold text-white mb-1">Alerte de performance</h3>
            <p className="text-sm text-white/50">
              Le service email montre des signes de latence accrue. L'équipe technique a été notifiée 
              et travaille sur la résolution du problème.
            </p>
            <p className="text-xs text-amber-400 mt-2">Signalé il y a 15 minutes</p>
          </div>
        </div>
      </motion.div>
    </div>
  );
}

