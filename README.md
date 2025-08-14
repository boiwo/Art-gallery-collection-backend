# Art Gallery Collection Manager (Flask CRUD)

A beginner-friendly Flask API with SQLite and SQLAlchemy that manages **Artists** and **Artworks** with full CRUD.

## Quick Start

```bash
# 1) Create and activate a virtual environment (Linux/macOS)
python3 -m venv .venv
source .venv/bin/activate

# (Windows PowerShell)
# py -m venv .venv
# .venv\Scripts\Activate.ps1

# 2) Install dependencies
pip install -r requirements.txt

# 3) Seed the database (add sample artists and artworks)
python seed.py --reset  # use --reset to recreate tables

# 4) Run the API
python app.py  # runs on http://127.0.0.1:5000
```

## Key Endpoints

- `GET  /health` – health check
- `POST /artists` – create
- `GET  /artists` – list (search: `?q=vincent`)
- `GET  /artists/<id>` – get one
- `PUT  /artists/<id>` – update
- `DELETE /artists/<id>` – delete (also deletes their artworks)

- `POST /artworks` – create
- `GET  /artworks` – list (search: `?q=starry`, sort: `?sort=title&order=asc`, pagination: `?page=1&per_page=10`)
- `GET  /artworks/<id>` – get one
- `PUT  /artworks/<id>` – update
- `DELETE /artworks/<id>` – delete

## Example cURL

```bash
# Create an artist
curl -X POST http://127.0.0.1:5000/artists   -H "Content-Type: application/json"   -d '{"name":"Vincent van Gogh","bio":"Post-Impressionist","birth_year":1853,"country":"Netherlands"}'

# List artworks (with artist info)
curl http://127.0.0.1:5000/artworks

# Create an artwork (replace artist_id with a real one from /artists)
curl -X POST http://127.0.0.1:5000/artworks   -H "Content-Type: application/json"   -d '{"title":"The Starry Night","artist_id":1,"year":1889,"medium":"Oil on canvas","is_available":true}'
```

## Next Steps
- Add authentication (e.g., JWT) for protected routes.
- File uploads for artwork images (Cloudinary/S3).
- Proper migrations with Flask-Migrate.
- Dockerize for easy deployment.
