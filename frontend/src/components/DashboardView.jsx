import React, { useState, useEffect } from 'react';
import { Activity, AlertTriangle, Car, ShieldCheck, Zap, Gauge, Radio, Play, Pause, PlusCircle, Trash2 } from 'lucide-react';
import MapView from './MapView';
import axios from 'axios';

export default function DashboardView({ nodes, edges, vehicles, incidents, analytics, onTriggerIncident, onClearIncident }) {
  const [selectedEdge, setSelectedEdge] = useState(null);
  const [incidentType, setIncidentType] = useState('ACCIDENT');

  const handleEdgeClick = (edge) => {
    setSelectedEdge(edge);
  };

  const handleAddIncident = () => {
    if (!selectedEdge) return;
    onTriggerIncident(selectedEdge.id, incidentType);
    setSelectedEdge(null);
  };

  return (
    <div className="space-y-6">
      {/* Top Key Metrics Banner */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        <div className="glass-card p-4 rounded-xl flex items-center space-x-4 border-l-4 border-brand-500">
          <div className="p-3 bg-brand-500/20 text-brand-400 rounded-lg">
            <Car className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-400 font-medium">Connected Vehicles</p>
            <h3 className="text-2xl font-bold text-white">{analytics?.active_vehicles_count || vehicles.length || 0}</h3>
            <p className="text-[10px] text-emerald-400 flex items-center mt-0.5">
              <Activity className="w-3 h-3 mr-1 animate-pulse" /> Live GPS Sync
            </p>
          </div>
        </div>

        <div className="glass-card p-4 rounded-xl flex items-center space-x-4 border-l-4 border-emerald-500">
          <div className="p-3 bg-emerald-500/20 text-emerald-400 rounded-lg">
            <Gauge className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-400 font-medium">City Avg Speed</p>
            <h3 className="text-2xl font-bold text-white">{analytics?.average_city_speed_kmh || 48.5} <span className="text-sm font-normal text-slate-400">km/h</span></h3>
            <p className="text-[10px] text-emerald-400 flex items-center mt-0.5">+4.2% Flow Efficiency</p>
          </div>
        </div>

        <div className="glass-card p-4 rounded-xl flex items-center space-x-4 border-l-4 border-amber-500">
          <div className="p-3 bg-amber-500/20 text-amber-400 rounded-lg">
            <AlertTriangle className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-400 font-medium">Congested Roads</p>
            <h3 className="text-2xl font-bold text-white">{analytics?.congested_roads_count || 0}</h3>
            <p className="text-[10px] text-amber-400 flex items-center mt-0.5">Monitored Segments</p>
          </div>
        </div>

        <div className="glass-card p-4 rounded-xl flex items-center space-x-4 border-l-4 border-brand-400">
          <div className="p-3 bg-brand-400/20 text-brand-300 rounded-lg">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-400 font-medium">Route Stability</p>
            <h3 className="text-2xl font-bold text-white">{analytics?.system_stability_score || 98.5}%</h3>
            <p className="text-[10px] text-brand-300 flex items-center mt-0.5">Emergency-only reroutes</p>
          </div>
        </div>

        <div className="glass-card p-4 rounded-xl flex items-center space-x-4 border-l-4 border-purple-500">
          <div className="p-3 bg-purple-500/20 text-purple-400 rounded-lg">
            <Zap className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-slate-400 font-medium">AI Load Balance Score</p>
            <h3 className="text-2xl font-bold text-white">{analytics?.social_optimum_load_balance_score || 94.2}</h3>
            <p className="text-[10px] text-purple-300 flex items-center mt-0.5">Social Optimum</p>
          </div>
        </div>
      </div>

      {/* Main Grid: Interactive Map & Control Panel */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 h-[560px]">
          <MapView
            nodes={nodes}
            edges={edges}
            vehicles={vehicles}
            incidents={incidents}
            onEdgeClick={handleEdgeClick}
          />
        </div>

        {/* Right Side Control Drawer */}
        <div className="space-y-4">
          {/* Incident Injector Modal / Card */}
          <div className="glass-panel p-5 rounded-xl space-y-4">
            <h3 className="text-base font-semibold text-white flex items-center">
              <Radio className="w-5 h-5 text-brand-400 mr-2 animate-pulse" />
              Traffic Incident Management
            </h3>

            {selectedEdge ? (
              <div className="bg-slate-800/80 p-3 rounded-lg border border-brand-500/40 space-y-3">
                <p className="text-xs text-brand-300 font-medium">Selected Road Segment:</p>
                <div className="text-sm font-bold text-white">{selectedEdge.road_name}</div>
                <div className="text-xs text-slate-400">Current Density: {selectedEdge.density}/{selectedEdge.capacity}</div>

                <div className="space-y-1">
                  <label className="text-xs text-slate-300">Select Incident Type:</label>
                  <select
                    value={incidentType}
                    onChange={(e) => setIncidentType(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-md p-2 text-xs text-white focus:outline-none focus:border-brand-500"
                  >
                    <option value="ACCIDENT">🚗💥 Vehicle Accident</option>
                    <option value="ROAD_CLOSURE">🚧 Road Block / Construction</option>
                    <option value="SEVERE_JAM">🚦 Severe Sudden Congestion</option>
                  </select>
                </div>

                <div className="flex space-x-2 pt-1">
                  <button
                    onClick={handleAddIncident}
                    className="flex-1 bg-rose-600 hover:bg-rose-500 text-white font-semibold text-xs py-2 px-3 rounded-lg transition-all shadow-md shadow-rose-600/30 flex items-center justify-center"
                  >
                    <PlusCircle className="w-4 h-4 mr-1" /> Trigger Incident
                  </button>
                  <button
                    onClick={() => setSelectedEdge(null)}
                    className="bg-slate-700 hover:bg-slate-600 text-slate-300 text-xs py-2 px-3 rounded-lg"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              <p className="text-xs text-slate-400 italic bg-slate-800/40 p-3 rounded-lg border border-slate-700/50">
                👉 Click any road segment on the map to inject a traffic jam, accident, or road closure.
              </p>
            )}

            {/* Active Incidents List */}
            <div className="space-y-2">
              <div className="text-xs font-semibold text-slate-300 uppercase tracking-wider">Active Incidents ({incidents.length})</div>
              {incidents.length === 0 ? (
                <p className="text-xs text-emerald-400 flex items-center bg-emerald-950/30 p-3 rounded-lg border border-emerald-800/40">
                  <ShieldCheck className="w-4 h-4 mr-2" /> All roads clear. No active hazards reported.
                </p>
              ) : (
                <div className="space-y-2 max-h-48 overflow-y-auto pr-1">
                  {incidents.map((inc) => (
                    <div key={inc.id || inc.road_segment_id} className="bg-rose-950/40 border border-rose-800/50 p-3 rounded-lg flex items-center justify-between text-xs">
                      <div>
                        <span className="font-bold text-rose-300">{inc.type}</span>
                        <p className="text-[11px] text-slate-400">Road ID: {inc.road_segment_id}</p>
                      </div>
                      <button
                        onClick={() => onClearIncident(inc.road_segment_id)}
                        className="bg-emerald-600/80 hover:bg-emerald-500 text-white p-1.5 rounded-md flex items-center text-[10px]"
                        title="Clear hazard"
                      >
                        <Trash2 className="w-3.5 h-3.5 mr-1" /> Clear
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Connected Vehicles Live Feed */}
          <div className="glass-panel p-5 rounded-xl space-y-3">
            <h3 className="text-xs font-semibold text-slate-300 uppercase tracking-wider">Active Fleet Live Feed ({vehicles.length})</h3>
            <div className="max-h-44 overflow-y-auto space-y-2 pr-1">
              {vehicles.map((v) => (
                <div key={v.id} className="bg-slate-800/60 p-2.5 rounded-lg flex items-center justify-between text-xs border border-slate-700/50">
                  <div className="flex items-center space-x-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-brand-500 animate-ping"></span>
                    <div>
                      <span className="font-bold text-white">{v.driver_name}</span>
                      <span className="text-[10px] text-slate-400 ml-2">({v.id})</span>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold text-brand-300">{Math.round(v.speed_kmh)} km/h</div>
                    <div className="text-[10px] text-slate-400">{v.status}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
