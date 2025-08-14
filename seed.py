from models import db, Artist, Artwork
from app import create_app

def run_seed(reset: bool = False):
    app = create_app()
    with app.app_context():
        if reset:
            db.drop_all()
        db.create_all()

        if Artist.query.first():
            print("Database already has data. Use --reset to recreate tables.")
            return

        # Create artists
        artists = {
            "Vincent van Gogh": Artist(name="Vincent van Gogh", bio="Dutch Post‑Impressionist painter.", birth_year=1853, death_year=1890, country="Netherlands"),
            "Leonardo da Vinci": Artist(name="Leonardo da Vinci", bio="Italian polymath of the High Renaissance.", birth_year=1452, death_year=1519, country="Italy"),
            "Salvador Dalí": Artist(name="Salvador Dalí", bio="Spanish surrealist artist.", birth_year=1904, death_year=1989, country="Spain"),
            "Johannes Vermeer": Artist(name="Johannes Vermeer", bio="Dutch Baroque Period painter.", birth_year=1632, death_year=1675, country="Netherlands"),
        }
        db.session.add_all(list(artists.values()))
        db.session.flush()  # assign IDs

        # Create artworks
        artworks = [
            Artwork(title="The Starry Night", artist_id=artists["Vincent van Gogh"].id, year=1889, medium="Oil on canvas", description="View from the asylum at Saint-Rémy.", is_available=True),
            Artwork(title="Mona Lisa", artist_id=artists["Leonardo da Vinci"].id, year=1503, medium="Oil on poplar panel", description="Portrait with an enigmatic smile.", is_available=False),
            Artwork(title="The Persistence of Memory", artist_id=artists["Salvador Dalí"].id, year=1931, medium="Oil on canvas", description="Melting clocks in a desert landscape.", is_available=True),
            Artwork(title="Girl with a Pearl Earring", artist_id=artists["Johannes Vermeer"].id, year=1665, medium="Oil on canvas", description="Tronie of a girl wearing a pearl earring.", is_available=True),
            Artwork(title="Irises", artist_id=artists["Vincent van Gogh"].id, year=1889, medium="Oil on canvas", description="A vibrant study of irises.", is_available=True),
            Artwork(title="The Last Supper", artist_id=artists["Leonardo da Vinci"].id, year=1498, medium="Tempera and oil on plaster", description="Jesus and disciples at the final meal.", is_available=False),
        ]
        db.session.add_all(artworks)
        db.session.commit()
        print(f"Seeded {len(artists)} artists and {len(artworks)} artworks.")

if __name__ == "__main__":
    import sys
    run_seed(reset="--reset" in sys.argv)
