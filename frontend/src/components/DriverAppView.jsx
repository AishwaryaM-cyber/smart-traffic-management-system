import React, { useState } from 'react';
import { Navigation, MapPin, Compass, AlertTriangle, ShieldCheck, User, LogIn, ChevronRight, CornerUpRight, ArrowUp, RefreshCw } from 'lucide-react';
import MapView from './MapView';

export default function DriverAppView({ nodes, edges, vehicles, incidents, onCalculateRoute }) {
  const [isLoggedIn, setIsLoggedIn] = useState(true);
  const [originNode, setOriginNode] = useState('N1');
  const [destNode, setDestNode] = useState('N16');
  const [currentRoute, setCurrentRoute] = useState(null);
  const [isNavigating, setIsNavigating] = useState(false);
  const [rerouteAlert, setRerouteAlert] = useState(null);

  const handleStartNavigation = async () => {
    try {
      const res = await onCalculateRoute(originNode, destNode);
      if (res) {
        setCurrentRoute(res);
        setIsNavigating(true);
        if (res.is_rerouted) {
          setRerouteAlert(res.reroute_reason);
        }
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="max-w-4xl mx-auto grid grid-cols-1 md:grid-cols-12 gap-8 items-start">
      {/* Left Mobile Device Simulator Frame */}
      <div className="md:col-span-5 flex justify-center">
        <div className="w-[340px] h-[680px] bg-slate-950 rounded-[45px] p-3 border-[6px] border-slate-800 shadow-2xl relative flex flex-col justify-between overflow-hidden">
          {/* Smartphone Speaker & Camera Notch */}
          <div className="absolute top-0 left-1/2 -translate-x-1/2 w-32 h-5 bg-slate-900 rounded-b-xl z-50 flex justify-center items-center">
            <div className="w-10 h-1 bg-slate-700 rounded-full"></div>
          </div>

          {/* Screen Content */}
          <div className="w-full h-full bg-slate-900 rounded-[35px] overflow-hidden flex flex-col pt-6 relative">

            {/* Mobile App Header */}
            <div className="p-4 bg-slate-800/80 border-b border-slate-700/50 flex items-center justify-between z-10 backdrop-blur-md">
              <div className="flex items-center space-x-2">
                <div className="p-1.5 bg-brand-600 rounded-lg text-white">
                  <Navigation className="w-4 h-4" />
                </div>
                <div>
                  <h4 className="text-xs font-bold text-white leading-none">SmartRoute AI</h4>
                  <p className="text-[9px] text-brand-300">Stable Navigation</p>
                </div>
              </div>
              <button
                onClick={() => setIsLoggedIn(!isLoggedIn)}
                className="text-[10px] bg-slate-700/60 hover:bg-slate-700 text-slate-300 px-2 py-1 rounded-full flex items-center"
              >
                <User className="w-3 h-3 mr-1" /> {isLoggedIn ? 'Driver' : 'Login'}
              </button>
            </div>

            {/* Emergency Reroute Toast Alert */}
            {rerouteAlert && (
              <div className="absolute top-16 left-3 right-3 z-40 bg-rose-600/95 text-white p-3 rounded-xl shadow-xl backdrop-blur-md border border-rose-400/30 animate-bounce">
                <div className="flex items-start space-x-2">
                  <AlertTriangle className="w-4 h-4 text-amber-300 shrink-0 mt-0.5" />
                  <div>
                    <h5 className="text-xs font-bold">EMERGENCY REROUTE</h5>
                    <p className="text-[10px] text-rose-100">{rerouteAlert}</p>
                  </div>
                </div>
              </div>
            )}

            {/* Interactive Map View Inside Smartphone */}
            <div className="flex-1 relative">
              <MapView
                nodes={nodes}
                edges={edges}
                vehicles={vehicles}
                incidents={incidents}
                activeRoute={currentRoute}
              />
            </div>

            {/* Navigation Overlay / Selector Sheet */}
            <div className="p-4 bg-slate-900/95 border-t border-slate-800 z-10 space-y-3">
              {!isNavigating ? (
                <div className="space-y-3">
                  <div className="text-xs font-bold text-slate-200">Plan Stable Trip</div>
                  <div className="space-y-2">
                    <div className="flex items-center space-x-2 bg-slate-800 p-2 rounded-lg text-xs">
                      <MapPin className="w-4 h-4 text-emerald-400 shrink-0" />
                      <select
                        value={originNode}
                        onChange={(e) => setOriginNode(e.target.value)}
                        className="bg-transparent w-full text-white focus:outline-none text-xs"
                      >
                        {nodes.map(n => (
                          <option key={n.id} value={n.id} className="bg-slate-900">{n.name} ({n.id})</option>
                        ))}
                      </select>
                    </div>

                    <div className="flex items-center space-x-2 bg-slate-800 p-2 rounded-lg text-xs">
                      <Compass className="w-4 h-4 text-rose-400 shrink-0" />
                      <select
                        value={destNode}
                        onChange={(e) => setDestNode(e.target.value)}
                        className="bg-transparent w-full text-white focus:outline-none text-xs"
                      >
                        {nodes.map(n => (
                          <option key={n.id} value={n.id} className="bg-slate-900">{n.name} ({n.id})</option>
                        ))}
                      </select>
                    </div>
                  </div>

                  <button
                    onClick={handleStartNavigation}
                    className="w-full bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs py-2.5 rounded-xl transition-all shadow-lg shadow-brand-600/40 flex items-center justify-center space-x-2"
                  >
                    <Navigation className="w-4 h-4" />
                    <span>Calculate Stable Route</span>
                  </button>
                </div>
              ) : (
                <div className="space-y-2">
                  <div className="bg-slate-800/90 p-3 rounded-xl border border-brand-500/30 flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <div className="p-2 bg-brand-500 text-white rounded-lg">
                        <ArrowUp className="w-5 h-5" />
                      </div>
                      <div>
                        <div className="text-xs font-bold text-white">In 250m, Continue Straight</div>
                        <div className="text-[10px] text-slate-400">Broadway Avenue • Speed limit 50 km/h</div>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center justify-between text-xs text-slate-300 px-1 pt-1">
                    <div>
                      <span className="text-[10px] text-slate-400">ETA</span>
                      <div className="font-bold text-emerald-400">6 mins</div>
                    </div>
                    <div>
                      <span className="text-[10px] text-slate-400">Route Lock</span>
                      <div className="font-bold text-brand-400 flex items-center">
                        <ShieldCheck className="w-3.5 h-3.5 mr-1" /> Locked
                      </div>
                    </div>
                    <button
                      onClick={() => setIsNavigating(false)}
                      className="bg-rose-600/80 hover:bg-rose-500 text-white text-[10px] font-bold px-3 py-1.5 rounded-lg"
                    >
                      End Trip
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Right Explanation Card */}
      <div className="md:col-span-7 space-y-6">
        <div className="glass-panel p-6 rounded-2xl space-y-4 border border-brand-500/30">
          <div className="flex items-center space-x-3">
            <div className="p-3 bg-brand-600/20 text-brand-400 rounded-xl">
              <ShieldCheck className="w-8 h-8" />
            </div>
            <div>
              <h3 className="text-xl font-bold text-white">Route Stability Lock Guarantee</h3>
              <p className="text-xs text-slate-400">Engineered to eliminate constant, confusing route changes.</p>
            </div>
          </div>

          <div className="space-y-3 text-xs text-slate-300 leading-relaxed">
            <p>
              Unlike traditional apps (like Google Maps or Waze) that frequently recalculate routes over 30-second time savings, our system keeps driver routes **locked and stable**.
            </p>
            <div className="bg-slate-800/70 p-4 rounded-xl border border-slate-700/50 space-y-2">
              <div className="font-semibold text-brand-300">Rerouting Policies:</div>
              <ul className="space-y-1.5 list-disc list-inside text-slate-400">
                <li><strong className="text-slate-200">Normal Conditions:</strong> Route stays 100% fixed for driver comfort and predictability.</li>
                <li><strong className="text-rose-400">Emergency Trigger:</strong> Automated reroute occurs <span className="underline">only</span> during verified accidents, road closures, or catastrophic gridlock ($\Delta &gt; 2.2\times$).</li>
              </ul>
            </div>
          </div>
        </div>

        {/* Route Details Card */}
        {currentRoute && (
          <div className="glass-card p-5 rounded-2xl space-y-3">
            <h4 className="text-sm font-bold text-white flex items-center">
              <Compass className="w-4 h-4 text-brand-400 mr-2" /> Current Active Route Analysis
            </h4>
            <div className="grid grid-cols-3 gap-3 text-center">
              <div className="bg-slate-800/60 p-3 rounded-lg">
                <div className="text-[10px] text-slate-400">Nodes</div>
                <div className="text-sm font-bold text-white">{currentRoute.route_nodes.join(' → ')}</div>
              </div>
              <div className="bg-slate-800/60 p-3 rounded-lg">
                <div className="text-[10px] text-slate-400">Cost Score</div>
                <div className="text-sm font-bold text-emerald-400">{currentRoute.estimated_cost}</div>
              </div>
              <div className="bg-slate-800/60 p-3 rounded-lg">
                <div className="text-[10px] text-slate-400">Status</div>
                <div className="text-sm font-bold text-brand-400">{currentRoute.reroute_reason}</div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
