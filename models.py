from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Artist(db.Model):
    __tablename__ = 'artists'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    bio = db.Column(db.Text)
    birth_year = db.Column(db.Integer)
    death_year = db.Column(db.Integer)
    country = db.Column(db.String(80))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    artworks = db.relationship(
        'Artwork',
        backref='artist',
        cascade='all, delete-orphan',
        lazy=True
    )

    def to_dict(self, include_artworks: bool = False):
        data = {
            "id": self.id,
            "name": self.name,
            "bio": self.bio,
            "birth_year": self.birth_year,
            "death_year": self.death_year,
            "country": self.country,
            "created_at": self.created_at.isoformat(),
        }
        if include_artworks:
            data["artworks"] = [a.to_dict() for a in self.artworks]
        return data


class Artwork(db.Model):
    __tablename__ = 'artworks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    year = db.Column(db.Integer)
    medium = db.Column(db.String(120))
    dimensions = db.Column(db.String(120))
    description = db.Column(db.Text)
    image_url = db.Column(db.String(300))
    price = db.Column(db.Float)
    is_available = db.Column(db.Boolean, default=True, nullable=False)

    artist_id = db.Column(db.Integer, db.ForeignKey('artists.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, include_artist: bool = False):
        data = {
            "id": self.id,
            "title": self.title,
            "year": self.year,
            "medium": self.medium,
            "dimensions": self.dimensions,
            "description": self.description,
            "image_url": self.image_url,
            "price": self.price,
            "is_available": self.is_available,
            "artist_id": self.artist_id,
            "created_at": self.created_at.isoformat(),
        }
        if include_artist and self.artist:
            data["artist"] = {
                "id": self.artist.id,
                "name": self.artist.name
            }
        return data
