# System Status API

A modern FastAPI-based REST API with an interactive web dashboard for monitoring system resources in real-time. Features a beautiful dark-mode UI with real-time gauges and metrics for CPU, memory, storage, network, and host system information.

## Features

### Dashboard
- 🎨 **Modern Dark UI**: Sleek Tailwind CSS design with dark mode
- 📊 **Circular Gauges**: Visual progress indicators for all metrics
- 🔄 **Real-time Updates**: Auto-refreshes every 5 seconds
- 📱 **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- ⚡ **Smooth Animations**: Polished transitions and hover effects

### API
- 🚀 **Fast & Modern**: Built with FastAPI for high performance
- 📊 **Real-time Metrics**: Collects live system data using psutil
- 📚 **Auto Documentation**: Interactive API docs with Swagger UI
- 🔄 **CORS Enabled**: Ready for cross-origin requests
- 🎯 **Type Safe**: Pydantic models for request/response validation

## Endpoints

All endpoints are prefixed with `/api/`:

- **GET `/api/cpu/`** - CPU information (model, utilization, frequencies, cores, temperature)
- **GET `/api/ram/`** - Memory statistics (total, available, cached, swap, process count)
- **GET `/api/storage/`** - Storage devices (total/available space per partition)
- **GET `/api/network/`** - Network interface data (interface, IP address, gateway, speed, rx/tx bytes)
- **GET `/api/host/`** - Host system info (uptime, OS, hostname, load average)

## Installation

### Prerequisites

- Python 3.13 or higher
- [uv](https://github.com/astral-sh/uv) package manager (recommended) or pip

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd Status
```

2. Create virtual environment and install dependencies:
```bash
# Using uv (recommended)
uv venv
uv sync

# Or using pip
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

## Usage

### Running the Server

```bash
# Using virtual environment Python
.venv\Scripts\python.exe main.py  # Windows
.venv/bin/python main.py  # Linux/Mac

# Or if venv is activated
python main.py
```

The server will start on `http://localhost:8000` with auto-reload enabled for development.

### Accessing the Dashboard

Open your browser and navigate to:
- **Dashboard**: http://localhost:8000/ (Interactive web UI with real-time metrics)
- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)

### Dashboard Features

The web dashboard provides:
- **CPU Monitoring**: Circular gauge showing utilization, core count, and temperature
- **Memory Usage**: Visual representation of RAM usage with total/used/available metrics
- **Storage Info**: Disk space usage for all mounted partitions
- **Network Stats**: Real-time upload/download statistics, IP address, and gateway
- **Host Information**: System details including hostname, OS, uptime, and load average

All metrics update automatically every 5 seconds. Click the refresh button in the header for manual updates.

### Example Requests

```bash
# Get CPU information
curl http://localhost:8000/api/cpu/

# Get memory statistics
curl http://localhost:8000/api/ram/

# Get storage information
curl http://localhost:8000/api/storage/

# Get network statistics
curl http://localhost:8000/api/network/

# Get host information
curl http://localhost:8000/api/host/
```

### Example Response

**GET `/api/cpu/`**:
```json
{
  "CPU": {
    "model": "AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD",
    "utilisation": 0.147,
    "temperatures": [],
    "frequencies": {
      "cpu0": {"now": 3200.0, "min": 1600.0, "base": null, "max": 4800.0},
      "cpu1": {"now": 3200.0, "min": 1600.0, "base": null, "max": 4800.0}
    },
    "count": 16,
    "cache": null,
    "cores": 8
  }
}
```

**GET `/api/network/`**:
```json
{
  "network": {
    "interface": "Wi-Fi",
    "speed": 130,
    "rx": 1735843840,
    "tx": 98156544,
    "ip_address": "192.168.1.3",
    "gateway": "192.168.1.1"
  }
}
```

## Project Structure

```
Status/
├── api/
│   ├── __init__.py      # Module exports
│   ├── app.py           # FastAPI application setup
│   ├── views.py         # API route handlers
│   ├── schemas.py       # Pydantic response models
│   └── services.py      # System metrics collection logic
├── main.py              # Application entry point
├── pyproject.toml       # Project dependencies
└── README.md
```

## Dependencies

- **fastapi** - Modern web framework for building APIs
- **uvicorn[standard]** - ASGI server with performance optimizations
- **psutil** - Cross-platform system and process utilities

## Development

### Configuration

Server configuration can be modified in `main.py`:

```python
uvicorn.run(
    "api.app:app",
    host="0.0.0.0",  # Listen on all interfaces
    port=8000,       # Server port
    reload=True,     # Auto-reload on code changes
)
```

### CORS Settings

CORS is configured in `api/app.py`. Modify as needed for production:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Platform Support

- ✅ Windows
- ✅ Linux
- ✅ macOS

Some metrics may vary by platform (e.g., temperature sensors, load average calculations).

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]
