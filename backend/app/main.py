import asyncio
import os
import socketio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import settings
from app.database import engine, Base
from app.simulation import simulation_engine
from app.routers import auth, routes, vehicles, incidents, analytics

# 1. Initialize Async Socket.IO Server
sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins="*"
)

# Connect Socket.IO to simulation engine
simulation_engine.sio = sio

# 2. Initialize FastAPI Application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 3. Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. Include REST Routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(routes.router, prefix=settings.API_V1_STR)
app.include_router(vehicles.router, prefix=settings.API_V1_STR)
app.include_router(incidents.router, prefix=settings.API_V1_STR)
app.include_router(analytics.router, prefix=settings.API_V1_STR)

# 5. Socket.IO Event Handlers
@sio.event
async def connect(sid, environ):
    print(f"Client Connected: {sid}")
    await sio.emit("connection_ack", {"status": "connected", "sid": sid}, to=sid)

@sio.event
async def disconnect(sid):
    print(f"Client Disconnected: {sid}")

@sio.event
async def request_simulation_tick(sid):
    vehicles_data = simulation_engine.tick()
    await sio.emit("vehicle_positions_update", list(vehicles_data.values()))

# 6. Background Simulation Task
simulation_task = None

async def run_simulation_loop():
    print("🚀 Real-Time Multi-Vehicle GPS Simulation Engine Started.")
    simulation_engine.initialize_vehicles(count=settings.SIMULATION_VEHICLE_COUNT)
    simulation_engine.is_running = True

    while simulation_engine.is_running:
        try:
            vehicles_state = simulation_engine.tick()
            # Broadcast vehicle positions to all connected clients
            await sio.emit("vehicle_positions_update", list(vehicles_state.values()))
            await asyncio.sleep(settings.SIMULATION_TICK_INTERVAL_MS / 1000.0)
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"Simulation tick error: {e}")
            await asyncio.sleep(1.0)

@app.on_event("startup")
async def startup_event():
    global simulation_task
    # Create DB tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Start background GPS simulation loop
    simulation_task = asyncio.create_task(run_simulation_loop())

@app.on_event("shutdown")
async def shutdown_event():
    global simulation_task
    simulation_engine.is_running = False
    if simulation_task:
        simulation_task.cancel()

# 7. Serve Static Frontend SPA if built
frontend_dist = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../frontend/dist"))
if os.path.exists(frontend_dist):
    assets_dir = os.path.join(frontend_dist, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = os.path.join(frontend_dist, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dist, "index.html"))

# 8. Wrap FastAPI with Socket.IO ASGI app
app_asgi = socketio.ASGIApp(sio, other_asgi_app=app)
