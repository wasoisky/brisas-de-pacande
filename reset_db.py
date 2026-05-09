from app import create_app, db

app = create_app()

with app.app_context():
    print("⚠️  Limpiando base de datos...")
    # Esto borra TODO (Tablas y datos)
    db.drop_all()
    # Esto recrea la estructura limpia basada en tus modelos
    db.create_all()
    print("✅ Base de datos reseteada. ¡Lista para pruebas!")