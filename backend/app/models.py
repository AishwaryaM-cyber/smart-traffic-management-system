from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="driver")
    created_at = Column(DateTime, default=datetime.utcnow)

class IntersectionNode(Base):
    __tablename__ = "intersection_nodes"

    id = Column(String(50), primary_key=True) # e.g. N1
    name = Column(String(100), nullable=False)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    has_signal = Column(Boolean, default=True)
    signal_status = Column(String(20), default="GREEN") # GREEN, YELLOW, RED
    signal_timer_sec = Column(Integer, default=30)

class RoadSegment(Base):
    __tablename__ = "road_segments"

    id = Column(String(50), primary_key=True) # e.g. E_N1_N2
    source_node_id = Column(String(50), ForeignKey("intersection_nodes.id"))
    target_node_id = Column(String(50), ForeignKey("intersection_nodes.id"))
    road_name = Column(String(150), nullable=False)
    length_meters = Column(Float, nullable=False)
    speed_limit_kmh = Column(Float, default=50.0)
    lane_count = Column(Integer, default=2)
    base_capacity = Column(Integer, default=30)
    current_density = Column(Integer, default=0)
    current_avg_speed = Column(Float, default=50.0)
    congestion_level = Column(String(20), default="FREE_FLOW")
    updated_at = Column(DateTime, default=datetime.utcnow)

class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(String(50), primary_key=True) # e.g. V-101
    driver_name = Column(String(100))
    vehicle_type = Column(String(30), default="SEDAN")
    status = Column(String(30), default="ACTIVE")
    current_lat = Column(Float)
    current_lng = Column(Float)
    current_speed = Column(Float, default=0.0)
    heading = Column(Float, default=0.0)
    current_road_id = Column(String(50), ForeignKey("road_segments.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

class VehicleLocation(Base):
    __tablename__ = "vehicle_locations"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(String(50), ForeignKey("vehicles.id", ondelete="CASCADE"))
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    speed = Column(Float, nullable=False)
    bearing = Column(Float)
    recorded_at = Column(DateTime, default=datetime.utcnow)

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(String(50), primary_key=True)
    road_segment_id = Column(String(50), ForeignKey("road_segments.id"))
    type = Column(String(50), nullable=False) # ACCIDENT, ROAD_CLOSURE, SEVERE_JAM
    description = Column(Text)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    severity = Column(String(20), default="HIGH")
    active = Column(Boolean, default=True)
    reported_at = Column(DateTime, default=datetime.utcnow)

class ActiveTrip(Base):
    __tablename__ = "active_trips"

    id = Column(String(50), primary_key=True)
    vehicle_id = Column(String(50), ForeignKey("vehicles.id", ondelete="CASCADE"))
    origin_node_id = Column(String(50), ForeignKey("intersection_nodes.id"))
    destination_node_id = Column(String(50), ForeignKey("intersection_nodes.id"))
    assigned_route_json = Column(Text, nullable=False)
    route_cost = Column(Float, nullable=False)
    route_locked = Column(Boolean, default=True)
    reroute_count = Column(Integer, default=0)
    start_time = Column(DateTime, default=datetime.utcnow)
    status = Column(String(30), default="IN_PROGRESS")
