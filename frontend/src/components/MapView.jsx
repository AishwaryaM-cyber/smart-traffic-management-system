import React, { useEffect, useRef } from 'react';

/**
 * Interactive Leaflet Map component rendering road network, color-coded congestion,
 * active vehicle positions, turn-by-turn routes, and click handlers for incident injection.
 */
export default function MapView({
  nodes = [],
  edges = [],
  vehicles = [],
  incidents = [],
  activeRoute = null,
  onNodeClick = null,
  onEdgeClick = null
}) {
  const mapRef = useRef(null);
  const leafletMap = useRef(null);
  const layersRef = useRef({
    edges: {},
    nodes: {},
    vehicles: {},
    incidents: {},
    routePolyline: null
  });

  useEffect(() => {
    if (!mapRef.current || leafletMap.current) return;
    if (typeof window === 'undefined' || !window.L) return;

    const L = window.L;
    // Default center NYC / City Grid
    const map = L.map(mapRef.current, {
      center: [40.7128, -74.0060],
      zoom: 14,
      zoomControl: false
    });

    L.control.zoom({ position: 'bottomright' }).addTo(map);

    // OpenStreetMap dark tile layer
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map);

    leafletMap.current = map;

    return () => {
      if (leafletMap.current) {
        leafletMap.current.remove();
        leafletMap.current = null;
      }
    };
  }, []);

  // Update Road Segments (Edges)
  useEffect(() => {
    if (!leafletMap.current || !window.L || !nodes.length || !edges.length) return;
    const L = window.L;
    const map = leafletMap.current;
    const nodeMap = {};
    nodes.forEach(n => { nodeMap[n.id] = n; });

    edges.forEach(edge => {
      const src = nodeMap[edge.source];
      const tgt = nodeMap[edge.target];
      if (!src || !tgt) return;

      const latlngs = [[src.lat, src.lng], [tgt.lat, tgt.lng]];

      let color = '#10b981'; // Green: Free Flow
      if (edge.congestion === 'MODERATE') color = '#f59e0b'; // Yellow
      if (edge.congestion === 'CONGESTED') color = '#ef4444'; // Red
      if (edge.congestion === 'CLOSED') color = '#0f172a'; // Black/Closed

      if (layersRef.current.edges[edge.id]) {
        layersRef.current.edges[edge.id].setStyle({ color });
      } else {
        const polyline = L.polyline(latlngs, {
          color,
          weight: 6,
          opacity: 0.85
        }).addTo(map);

        polyline.on('click', () => {
          if (onEdgeClick) onEdgeClick(edge);
        });

        polyline.bindTooltip(`<b>${edge.road_name}</b><br/>Speed: ${edge.avg_speed || 50} km/h<br/>Vehicles: ${edge.density || 0}/${edge.capacity || 10}`);
        layersRef.current.edges[edge.id] = polyline;
      }
    });
  }, [nodes, edges]);

  // Update Vehicles
  useEffect(() => {
    if (!leafletMap.current || !window.L) return;
    const L = window.L;
    const map = leafletMap.current;

    const activeVehicleIds = new Set(vehicles.map(v => v.id));

    // Remove old markers
    Object.keys(layersRef.current.vehicles).forEach(vid => {
      if (!activeVehicleIds.has(vid)) {
        map.removeLayer(layersRef.current.vehicles[vid]);
        delete layersRef.current.vehicles[vid];
      }
    });

    vehicles.forEach(v => {
      if (!v.lat || !v.lng) return;

      const isEmergency = v.vehicle_type === 'EMERGENCY';
      const iconClass = isEmergency ? 'vehicle-marker-icon vehicle-marker-emergency' : 'vehicle-marker-icon';

      const customIcon = L.divIcon({
        className: 'custom-vehicle-div-icon',
        html: `<div class="${iconClass}">${v.id.replace('V-', '')}</div>`,
        iconSize: [28, 28],
        iconAnchor: [14, 14]
      });

      if (layersRef.current.vehicles[v.id]) {
        layersRef.current.vehicles[v.id].setLatLng([v.lat, v.lng]);
        layersRef.current.vehicles[v.id].setIcon(customIcon);
      } else {
        const marker = L.marker([v.lat, v.lng], { icon: customIcon }).addTo(map);
        marker.bindTooltip(`<b>${v.driver_name} (${v.id})</b><br/>Speed: ${Math.round(v.speed_kmh)} km/h<br/>Status: ${v.status}`);
        layersRef.current.vehicles[v.id] = marker;
      }
    });
  }, [vehicles]);

  // Render Active Route Polyline for Driver View
  useEffect(() => {
    if (!leafletMap.current || !window.L) return;
    const L = window.L;
    const map = leafletMap.current;

    if (layersRef.current.routePolyline) {
      map.removeLayer(layersRef.current.routePolyline);
      layersRef.current.routePolyline = null;
    }

    if (activeRoute && activeRoute.route_coordinates && activeRoute.route_coordinates.length > 1) {
      const latlngs = activeRoute.route_coordinates.map(c => [c.lat, c.lng]);
      const routeLine = L.polyline(latlngs, {
        color: '#3b82f6',
        weight: 8,
        opacity: 0.9,
        dashArray: '10, 10'
      }).addTo(map);

      layersRef.current.routePolyline = routeLine;
    }
  }, [activeRoute]);

  return (
    <div className="relative w-full h-full min-h-[450px] rounded-xl overflow-hidden shadow-2xl border border-slate-700/50">
      <div ref={mapRef} className="w-full h-full min-h-[450px]" />
      <div className="absolute top-4 left-4 z-[1000] glass-panel p-3 rounded-lg flex items-center space-x-4 text-xs font-medium">
        <div className="flex items-center space-x-1.5"><span className="w-3 h-3 rounded-full bg-emerald-500 shadow-sm shadow-emerald-500/50"></span><span>Free Flow</span></div>
        <div className="flex items-center space-x-1.5"><span className="w-3 h-3 rounded-full bg-amber-500 shadow-sm shadow-amber-500/50"></span><span>Moderate</span></div>
        <div className="flex items-center space-x-1.5"><span className="w-3 h-3 rounded-full bg-rose-500 shadow-sm shadow-rose-500/50"></span><span>Congested</span></div>
        <div className="flex items-center space-x-1.5"><span className="w-3 h-3 rounded-full bg-slate-900 border border-slate-600 shadow-sm"></span><span>Road Closed</span></div>
      </div>
    </div>
  );
}
