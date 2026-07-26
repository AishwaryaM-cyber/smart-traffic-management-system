import React, { useState, useEffect } from 'react';
import { LayoutDashboard, Smartphone, Cpu, Activity, RefreshCw, Sliders, Radio, AlertOctagon } from 'lucide-react';
import DashboardView from './components/DashboardView';
import DriverAppView from './components/DriverAppView';
import AIInspectorView from './components/AIInspectorView';
import io from 'socket.io-client';
import axios from 'axios';

const API_BASE = '/api/v1';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard'); // 'dashboard', 'driver', 'ai_inspector'
  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [isConnected, setIsConnected] = useState(false);

  // Fetch initial graph network and data
  const fetchData = async () => {
    try {
      const graphRes = await axios.get(`${API_BASE}/routes/network-graph`);
      if (graphRes.data) {
        setNodes(graphRes.data.nodes || []);
        setEdges(graphRes.data.edges || []);
        setIncidents(graphRes.data.incidents || []);
      }

      const vehRes = await axios.get(`${API_BASE}/vehicles`);
      if (vehRes.data) {
        setVehicles(vehRes.data);
      }

      const analyticsRes = await axios.get(`${API_BASE}/analytics/summary`);
      if (analyticsRes.data) {
        setAnalytics(analyticsRes.data);
      }
    } catch (err) {
      console.warn("Backend API connecting...", err.message);
    }
  };

  useEffect(() => {
    fetchData();

    // Socket.IO real-time connection
    const socket = io('/', {
      transports: ['websocket', 'polling']
    });

    socket.on('connect', () => {
      setIsConnected(true);
    });

    socket.on('disconnect', () => {
      setIsConnected(false);
    });

    socket.on('vehicle_positions_update', (updatedVehicles) => {
      setVehicles(updatedVehicles);
    });

    socket.on('incident_reported', () => {
      fetchData();
    });

    socket.on('incident_cleared', () => {
      fetchData();
    });

    const interval = setInterval(fetchData, 5000);

    return () => {
      socket.disconnect();
      clearInterval(interval);
    };
  }, []);

  const handleTriggerIncident = async (roadSegmentId, type) => {
    try {
      await axios.post(`${API_BASE}/incidents`, {
        road_segment_id: roadSegmentId,
        type: type,
        description: `User triggered ${type}`,
        severity: "HIGH"
      });
      fetchData();
    } catch (err) {
      console.error("Failed to trigger incident:", err);
    }
  };

  const handleClearIncident = async (roadSegmentId) => {
    try {
      await axios.delete(`${API_BASE}/incidents/${roadSegmentId}`);
      fetchData();
    } catch (err) {
      console.error("Failed to clear incident:", err);
    }
  };

  const handleCalculateRoute = async (origin, dest) => {
    try {
      const res = await axios.post(`${API_BASE}/routes/calculate`, {
        origin_node_id: origin,
        destination_node_id: dest
      });
      return res.data;
    } catch (err) {
      console.error("Route calculation error:", err);
      return null;
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
      {/* Top Header & Navigation Bar */}
      <header className="bg-slate-900/90 border-b border-slate-800 sticky top-0 z-50 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          
          {/* Logo & System Brand */}
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-gradient-to-tr from-brand-600 to-brand-400 rounded-xl flex items-center justify-center shadow-lg shadow-brand-500/30">
              <Activity className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-base font-extrabold text-white tracking-tight flex items-center">
                Smart Traffic Guidance <span className="ml-2 text-[10px] bg-brand-500/20 text-brand-400 border border-brand-500/40 px-2 py-0.5 rounded-full uppercase tracking-wider font-semibold">AI v1.0</span>
              </h1>
              <p className="text-[11px] text-slate-400">City-Wide Centralized Traffic Load Balancer</p>
            </div>
          </div>

          {/* Navigation View Switcher Tabs */}
          <nav className="flex items-center space-x-1 bg-slate-800/80 p-1 rounded-xl border border-slate-700/50">
            <button
              onClick={() => setActiveTab('dashboard')}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg text-xs font-semibold transition-all ${
                activeTab === 'dashboard'
                  ? 'bg-brand-600 text-white shadow-md shadow-brand-600/30'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-700/50'
              }`}
            >
              <LayoutDashboard className="w-4 h-4" />
              <span>City Dashboard</span>
            </button>

            <button
              onClick={() => setActiveTab('driver')}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg text-xs font-semibold transition-all ${
                activeTab === 'driver'
                  ? 'bg-brand-600 text-white shadow-md shadow-brand-600/30'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-700/50'
              }`}
            >
              <Smartphone className="w-4 h-4" />
              <span>Driver Mobile App</span>
            </button>

            <button
              onClick={() => setActiveTab('ai_inspector')}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg text-xs font-semibold transition-all ${
                activeTab === 'ai_inspector'
                  ? 'bg-brand-600 text-white shadow-md shadow-brand-600/30'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-700/50'
              }`}
            >
              <Cpu className="w-4 h-4" />
              <span>AI Inspector</span>
            </button>
          </nav>

          {/* Real-Time Socket Connection Indicator */}
          <div className="flex items-center space-x-2">
            <span className={`w-2.5 h-2.5 rounded-full ${isConnected ? 'bg-emerald-500 animate-pulse' : 'bg-amber-500'}`}></span>
            <span className="text-xs font-medium text-slate-400">{isConnected ? 'Live WebSocket' : 'Connecting'}</span>
          </div>
        </div>
      </header>

      {/* Main View Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {activeTab === 'dashboard' && (
          <DashboardView
            nodes={nodes}
            edges={edges}
            vehicles={vehicles}
            incidents={incidents}
            analytics={analytics}
            onTriggerIncident={handleTriggerIncident}
            onClearIncident={handleClearIncident}
          />
        )}

        {activeTab === 'driver' && (
          <DriverAppView
            nodes={nodes}
            edges={edges}
            vehicles={vehicles}
            incidents={incidents}
            onCalculateRoute={handleCalculateRoute}
          />
        )}

        {activeTab === 'ai_inspector' && (
          <AIInspectorView analytics={analytics} />
        )}
      </main>
    </div>
  );
}
