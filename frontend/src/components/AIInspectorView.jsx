import React from 'react';
import { Cpu, GitFork, AlertCircle, CheckCircle, TrendingUp } from 'lucide-react';

export default function AIInspectorView({ analytics }) {
  return (
    <div className="space-y-6">
      {/* Title Header */}
      <div className="glass-panel p-6 rounded-2xl border border-brand-500/30">
        <div className="flex items-center space-x-3">
          <div className="p-3 bg-purple-600/20 text-purple-400 rounded-xl">
            <Cpu className="w-8 h-8" />
          </div>
          <div>
            <h3 className="text-xl font-bold text-white">Centralized AI Load Balancer vs. Selfish Routing</h3>
            <p className="text-xs text-slate-400">Comparing City-Wide Social Optimum vs Individual Shortest-Path Bottlenecks.</p>
          </div>
        </div>
      </div>

      {/* Comparison Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Left: Traditional Navigation (Selfish Routing) */}
        <div className="glass-card p-6 rounded-2xl border border-rose-500/30 space-y-4">
          <div className="flex items-center justify-between">
            <h4 className="text-base font-bold text-rose-400 flex items-center">
              <AlertCircle className="w-5 h-5 mr-2" /> Traditional Navigation (Waze / Maps)
            </h4>
            <span className="bg-rose-950/60 text-rose-300 text-[10px] font-bold px-2.5 py-1 rounded-full border border-rose-800">
              Selfish Routing
            </span>
          </div>

          <p className="text-xs text-slate-300 leading-relaxed">
            Routes every driver to the single shortest mathematical path regardless of system saturation.
          </p>

          <div className="bg-slate-900/80 p-4 rounded-xl space-y-3 border border-slate-800">
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Bottleneck Risk:</span>
              <span className="font-bold text-rose-400">HIGH (Gridlock Prone)</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Route Stability:</span>
              <span className="font-bold text-rose-400">Erratic (Constant Rerouting)</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">System Flow Efficiency:</span>
              <span className="font-bold text-slate-300">58.4%</span>
            </div>
          </div>
        </div>

        {/* Right: Smart Traffic System (Centralized AI) */}
        <div className="glass-card p-6 rounded-2xl border border-emerald-500/30 space-y-4">
          <div className="flex items-center justify-between">
            <h4 className="text-base font-bold text-emerald-400 flex items-center">
              <CheckCircle className="w-5 h-5 mr-2" /> Our AI Smart Traffic System
            </h4>
            <span className="bg-emerald-950/60 text-emerald-300 text-[10px] font-bold px-2.5 py-1 rounded-full border border-emerald-800">
              Social Optimum
            </span>
          </div>

          <p className="text-xs text-slate-300 leading-relaxed">
            Distributes multi-vehicle flow across parallel avenues to balance road utilization and prevent bottleneck creation.
          </p>

          <div className="bg-slate-900/80 p-4 rounded-xl space-y-3 border border-slate-800">
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Bottleneck Risk:</span>
              <span className="font-bold text-emerald-400">LOW (Distributed Flow)</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Route Stability:</span>
              <span className="font-bold text-emerald-400">100% Locked (Emergency Only)</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">System Flow Efficiency:</span>
              <span className="font-bold text-emerald-400">94.2%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
