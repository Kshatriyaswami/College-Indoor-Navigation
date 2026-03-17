# SNJB Navigation Backend

This is the Python-based graph engine for dynamic route computation.

## Prerequisites
- Python 3.8+
- PostgreSQL

## Setup
1. Create a PostgreSQL database named `snjb_navigation`.
2. Run the schema: `psql -d snjb_navigation -f schema.sql`.
3. Install dependencies: `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and fill in your credentials.
5. Run the migration: `python migrate_data.py`.
6. Start the server: `python app.py`.

## API Endpoints
### POST `/api/route`
Computes the shortest path between two nodes.

**Request Payload:**
```json
{
  "start": "node-g-ent-main",
  "end": "lab-f1"
}
```

**Response:**
```json
{
  "status": "success",
  "route": {
    "path": ["node-g-ent-main", "node-g-cor-main", ...],
    "steps": [
      {
        "id": "step-1",
        "instruction": "Start at Main Building Entrance.",
        "focus": "ENT",
        "floor": "ground"
      },
      ...
    ]
  }
}
```
