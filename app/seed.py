import datetime as dt

from geoalchemy2.elements import WKTElement
from sqlalchemy import func, select

from app.db import SessionLocal, init_db
from app.models import Report
from app.services.geospatial import is_inside_pnm


SAMPLE_REPORTS = [
    {
        "waste_type": "Plástico",
        "quantity": "Mucho",
        "latitude": 8.9950,
        "longitude": -79.5450,
        "comment": "Botellas y bolsas cerca del sendero.",
    },
    {
        "waste_type": "Papel",
        "quantity": "Medio",
        "latitude": 8.9982,
        "longitude": -79.5485,
        "comment": "Servilletas junto a un area de descanso.",
    },
    {
        "waste_type": "Vidrio",
        "quantity": "Poco",
        "latitude": 8.9932,
        "longitude": -79.5512,
        "comment": "Fragmentos pequenos de botella.",
    },
    {
        "waste_type": "Orgánico",
        "quantity": "Medio",
        "latitude": 9.0011,
        "longitude": -79.5468,
        "comment": "Restos de comida en una banca.",
    },
    {
        "waste_type": "Metal",
        "quantity": "Poco",
        "latitude": 8.9904,
        "longitude": -79.5415,
        "comment": "Latas dispersas.",
    },
    {
        "waste_type": "Plástico",
        "quantity": "Mucho",
        "latitude": 8.9964,
        "longitude": -79.5442,
        "comment": "Acumulacion despues de lluvia.",
    },
]


def main() -> None:
    init_db()
    db = SessionLocal()
    try:
        existing = db.scalar(select(func.count()).select_from(Report)) or 0
        if existing:
            print(f"La base ya contiene {existing} reportes. No se insertaron duplicados.")
            return

        now = dt.datetime.now(dt.UTC)
        for index, item in enumerate(SAMPLE_REPORTS):
            db.add(
                Report(
                    waste_type=item["waste_type"],
                    quantity=item["quantity"],
                    comment=item["comment"],
                    created_at=now - dt.timedelta(days=index),
                    location=WKTElement(
                        f"POINT({item['longitude']} {item['latitude']})",
                        srid=4326,
                    ),
                    in_park=is_inside_pnm(item["latitude"], item["longitude"]),
                )
            )
        db.commit()
        print(f"Se insertaron {len(SAMPLE_REPORTS)} reportes de ejemplo.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
