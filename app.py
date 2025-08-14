import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from sqlalchemy import asc, desc, or_
from models import db, Artist, Artwork

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///gallery.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    CORS(app)
    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not Found"}), 404

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": "Bad Request", "message": str(e)}), 400

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    # -------- Artists -------- #
    @app.post("/artists")
    def create_artist():
        data = request.get_json(silent=True) or {}
        name = data.get("name")
        if not name:
            return jsonify({"error": "Validation", "message": "Field 'name' is required."}), 400

        artist = Artist(
            name=name,
            bio=data.get("bio"),
            birth_year=(int(data["birth_year"]) if str(data.get("birth_year")).isdigit() else None) if data.get("birth_year") is not None else None,
            death_year=(int(data["death_year"]) if str(data.get("death_year")).isdigit() else None) if data.get("death_year") is not None else None,
            country=data.get("country"),
        )
        db.session.add(artist)
        db.session.commit()
        return jsonify(artist.to_dict()), 201

    @app.get("/artists")
    def list_artists():
        q = request.args.get("q")
        query = Artist.query
        if q:
            query = query.filter(Artist.name.ilike(f"%{q}%"))
        artists = query.order_by(asc(Artist.name)).all()
        return jsonify([a.to_dict() for a in artists]), 200

    @app.get("/artists/<int:artist_id>")
    def get_artist(artist_id):
        artist = Artist.query.get_or_404(artist_id)
        return jsonify(artist.to_dict(include_artworks=True)), 200

    @app.put("/artists/<int:artist_id>")
    def update_artist(artist_id):
        artist = Artist.query.get_or_404(artist_id)
        data = request.get_json(silent=True) or {}

        if "name" in data and not data["name"]:
            return jsonify({"error": "Validation", "message": "Field 'name' cannot be empty."}), 400

        for field in ["name", "bio", "country"]:
            if field in data:
                setattr(artist, field, data[field])

        if "birth_year" in data:
            try:
                artist.birth_year = int(data["birth_year"]) if data["birth_year"] is not None else None
            except (TypeError, ValueError):
                return jsonify({"error": "Validation", "message": "birth_year must be an integer"}), 400

        if "death_year" in data:
            try:
                artist.death_year = int(data["death_year"]) if data["death_year"] is not None else None
            except (TypeError, ValueError):
                return jsonify({"error": "Validation", "message": "death_year must be an integer"}), 400

        db.session.commit()
        return jsonify(artist.to_dict(include_artworks=True)), 200

    @app.delete("/artists/<int:artist_id>")
    def delete_artist(artist_id):
        artist = Artist.query.get_or_404(artist_id)
        db.session.delete(artist)
        db.session.commit()
        return jsonify({"message": f"Artist {artist_id} deleted."}), 200

    # -------- Artworks -------- #
    @app.post("/artworks")
    def create_artwork():
        data = request.get_json(silent=True) or {}
        title = data.get("title")
        artist_id = data.get("artist_id")

        if not title:
            return jsonify({"error": "Validation", "message": "Field 'title' is required."}), 400
        if not artist_id:
            return jsonify({"error": "Validation", "message": "Field 'artist_id' is required."}), 400

        artist = Artist.query.get(artist_id)
        if not artist:
            return jsonify({"error": "Validation", "message": f"Artist with id {artist_id} not found."}), 400

        def to_int(v):
            try:
                return int(v) if v is not None else None
            except (TypeError, ValueError):
                return None

        def to_float(v):
            try:
                return float(v) if v is not None else None
            except (TypeError, ValueError):
                return None

        artwork = Artwork(
            title=title,
            year=to_int(data.get("year")),
            medium=data.get("medium"),
            dimensions=data.get("dimensions"),
            description=data.get("description"),
            image_url=data.get("image_url"),
            price=to_float(data.get("price")),
            is_available=bool(data.get("is_available")) if data.get("is_available") is not None else True,
            artist_id=int(artist_id),
        )
        db.session.add(artwork)
        db.session.commit()
        return jsonify(artwork.to_dict(include_artist=True)), 201

    @app.get("/artworks")
    def list_artworks():
        q = request.args.get("q")
        sort = request.args.get("sort", "created_at")
        order = request.args.get("order", "desc")
        page = int(request.args.get("page", 1))
        per_page = max(1, min(50, int(request.args.get("per_page", 10))))

        query = Artwork.query
        if q:
            like = f"%{q}%"
            query = query.filter(or_(Artwork.title.ilike(like), Artwork.description.ilike(like)))

        sort_map = {
            "title": Artwork.title,
            "year": Artwork.year,
            "price": Artwork.price,
            "created_at": Artwork.created_at,
        }
        sort_col = sort_map.get(sort, Artwork.created_at)
        query = query.order_by(desc(sort_col) if order.lower() == "desc" else asc(sort_col))

        # Flask-SQLAlchemy 3.x style pagination
        pagination = db.paginate(query, page=page, per_page=per_page, error_out=False)
        return jsonify({
            "items": [a.to_dict(include_artist=True) for a in pagination.items],
            "page": page,
            "per_page": per_page,
            "total": pagination.total,
            "pages": pagination.pages
        }), 200

    @app.get("/artworks/<int:artwork_id>")
    def get_artwork(artwork_id):
        artwork = Artwork.query.get_or_404(artwork_id)
        return jsonify(artwork.to_dict(include_artist=True)), 200

    @app.put("/artworks/<int:artwork_id>")
    def update_artwork(artwork_id):
        artwork = Artwork.query.get_or_404(artwork_id)
        data = request.get_json(silent=True) or {}

        if "title" in data and not data["title"]:
            return jsonify({"error": "Validation", "message": "Field 'title' cannot be empty."}), 400

        if "artist_id" in data:
            try:
                new_artist_id = int(data["artist_id"]) if data["artist_id"] is not None else None
            except (TypeError, ValueError):
                return jsonify({"error": "Validation", "message": "artist_id must be an integer"}), 400
            if new_artist_id is None or not Artist.query.get(new_artist_id):
                return jsonify({"error": "Validation", "message": f"Artist with id {data['artist_id']} not found."}), 400
            artwork.artist_id = new_artist_id

        # Simple type conversions
        converters = {
            "year": int,
            "price": float,
            "is_available": bool,
        }
        for field in ["title", "medium", "dimensions", "description", "image_url"]:
            if field in data:
                setattr(artwork, field, data[field])

        for field, conv in converters.items():
            if field in data:
                try:
                    setattr(artwork, field, conv(data[field]) if data[field] is not None else None)
                except (TypeError, ValueError):
                    return jsonify({"error": "Validation", "message": f"{field} has invalid type"}), 400

        db.session.commit()
        return jsonify(artwork.to_dict(include_artist=True)), 200

    @app.delete("/artworks/<int:artwork_id>")
    def delete_artwork(artwork_id):
        artwork = Artwork.query.get_or_404(artwork_id)
        db.session.delete(artwork)
        db.session.commit()
        return jsonify({"message": f"Artwork {artwork_id} deleted."}), 200

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
