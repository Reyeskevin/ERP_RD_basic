from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

DATABASE_URL = "sqlite:///inventario.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=NullPool
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Columnas agregadas despues de creada la tabla: create_all no altera
# tablas existentes, asi que se agregan aqui si faltan.
COLUMNAS_NUEVAS = {
    "clientes": [
        ("ciudad", "VARCHAR DEFAULT ''"),
    ],
    "pedidos": [
        ("descuento", "FLOAT DEFAULT 0"),
        ("observaciones", "VARCHAR"),
        ("numero_remision", "INTEGER"),
        ("fecha_remision", "VARCHAR"),
    ],
}


def asegurar_columnas():

    with engine.begin() as conn:

        for tabla, columnas in COLUMNAS_NUEVAS.items():

            existentes = {
                fila[1]
                for fila in conn.exec_driver_sql(
                    f"PRAGMA table_info({tabla})"
                )
            }

            for nombre, tipo in columnas:
                if nombre not in existentes:
                    conn.exec_driver_sql(
                        f"ALTER TABLE {tabla} ADD COLUMN {nombre} {tipo}"
                    )

        conn.exec_driver_sql(
            "CREATE UNIQUE INDEX IF NOT EXISTS ix_pedidos_numero_remision "
            "ON pedidos (numero_remision)"
        )
