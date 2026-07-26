-- ==========================================
-- Smart AI Traffic System PostgreSQL Schema
-- ==========================================

-- Drop existing tables if needed
DROP TABLE IF EXISTS emergency_reroute_logs CASCADE;
DROP TABLE IF EXISTS active_trips CASCADE;
DROP TABLE IF EXISTS incidents CASCADE;
DROP TABLE IF EXISTS vehicle_locations CASCADE;
DROP TABLE IF EXISTS vehicles CASCADE;
DROP TABLE IF EXISTS road_segments CASCADE;
DROP TABLE IF EXISTS intersection_nodes CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- 1. Users Table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'driver', -- 'driver', 'operator', 'admin'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Intersection Nodes (City Graph Nodes)
CREATE TABLE intersection_nodes (
    id VARCHAR(50) PRIMARY KEY, -- e.g. 'N1', 'N2', 'N3'
    name VARCHAR(100) NOT NULL,
    lat DOUBLE PRECISION NOT NULL,
    lng DOUBLE PRECISION NOT NULL,
    has_signal BOOLEAN DEFAULT TRUE,
    signal_status VARCHAR(20) DEFAULT 'GREEN', -- 'GREEN', 'YELLOW', 'RED'
    signal_timer_sec INT DEFAULT 30
);

-- 3. Road Segments (City Graph Edges)
CREATE TABLE road_segments (
    id VARCHAR(50) PRIMARY KEY, -- e.g. 'E_N1_N2'
    source_node_id VARCHAR(50) REFERENCES intersection_nodes(id),
    target_node_id VARCHAR(50) REFERENCES intersection_nodes(id),
    road_name VARCHAR(150) NOT NULL,
    length_meters DOUBLE PRECISION NOT NULL,
    speed_limit_kmh DOUBLE PRECISION DEFAULT 50.0,
    lane_count INT DEFAULT 2,
    base_capacity INT DEFAULT 30, -- Max optimal vehicle density
    current_density INT DEFAULT 0,
    current_avg_speed DOUBLE PRECISION DEFAULT 50.0,
    congestion_level VARCHAR(20) DEFAULT 'FREE_FLOW', -- 'FREE_FLOW', 'MODERATE', 'CONGESTED', 'CLOSED'
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 4. Vehicles Table
CREATE TABLE vehicles (
    id VARCHAR(50) PRIMARY KEY, -- e.g. 'V-101'
    driver_name VARCHAR(100),
    vehicle_type VARCHAR(30) DEFAULT 'SEDAN', -- 'SEDAN', 'BUS', 'TRUCK', 'EMERGENCY'
    status VARCHAR(30) DEFAULT 'ACTIVE', -- 'IDLE', 'ACTIVE', 'COMPLETED'
    current_lat DOUBLE PRECISION,
    current_lng DOUBLE PRECISION,
    current_speed DOUBLE PRECISION DEFAULT 0.0,
    heading DOUBLE PRECISION DEFAULT 0.0,
    current_road_id VARCHAR(50) REFERENCES road_segments(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 5. GPS Location Logs
CREATE TABLE vehicle_locations (
    id BIGSERIAL PRIMARY KEY,
    vehicle_id VARCHAR(50) REFERENCES vehicles(id) ON DELETE CASCADE,
    lat DOUBLE PRECISION NOT NULL,
    lng DOUBLE PRECISION NOT NULL,
    speed DOUBLE PRECISION NOT NULL,
    bearing DOUBLE PRECISION,
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 6. Incidents Table (Accidents, Road Closures, Jams)
CREATE TABLE incidents (
    id VARCHAR(50) PRIMARY KEY,
    road_segment_id VARCHAR(50) REFERENCES road_segments(id),
    type VARCHAR(50) NOT NULL, -- 'ACCIDENT', 'ROAD_CLOSURE', 'SEVERE_JAM'
    description TEXT,
    lat DOUBLE PRECISION NOT NULL,
    lng DOUBLE PRECISION NOT NULL,
    severity VARCHAR(20) DEFAULT 'HIGH', -- 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'
    active BOOLEAN DEFAULT TRUE,
    reported_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP WITH TIME ZONE
);

-- 7. Active Trips & Route Lock Table
CREATE TABLE active_trips (
    id VARCHAR(50) PRIMARY KEY,
    vehicle_id VARCHAR(50) REFERENCES vehicles(id) ON DELETE CASCADE,
    origin_node_id VARCHAR(50) REFERENCES intersection_nodes(id),
    destination_node_id VARCHAR(50) REFERENCES intersection_nodes(id),
    assigned_route_json TEXT NOT NULL, -- JSON array of node IDs
    route_cost DOUBLE PRECISION NOT NULL,
    route_locked BOOLEAN DEFAULT TRUE,
    reroute_count INT DEFAULT 0,
    start_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(30) DEFAULT 'IN_PROGRESS' -- 'IN_PROGRESS', 'ARRIVED', 'REROUTED'
);

-- 8. Emergency Reroute History Log
CREATE TABLE emergency_reroute_logs (
    id SERIAL PRIMARY KEY,
    trip_id VARCHAR(50) REFERENCES active_trips(id),
    vehicle_id VARCHAR(50) REFERENCES vehicles(id),
    incident_id VARCHAR(50) REFERENCES incidents(id),
    old_route_json TEXT NOT NULL,
    new_route_json TEXT NOT NULL,
    reroute_reason VARCHAR(255) NOT NULL,
    cost_delta DOUBLE PRECISION NOT NULL,
    triggered_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for maximum real-time query efficiency
CREATE INDEX idx_vehicle_loc_time ON vehicle_locations (vehicle_id, recorded_at DESC);
CREATE INDEX idx_road_segments_nodes ON road_segments (source_node_id, target_node_id);
CREATE INDEX idx_incidents_active ON incidents (active, road_segment_id);
