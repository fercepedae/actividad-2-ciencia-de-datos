import pandas as pd
import random
import numpy as np
from pymongo import MongoClient
from datetime import datetime

# =========================
# 1. GENERAR DATASET
# =========================

def generar_datos(n=1000):
    estados_civiles = ["Soltero", "Casado", "Divorciado"]
    tipos_empleo = ["Tiempo completo", "Medio tiempo", "Freelance"]

    data = []

    for i in range(n):
        registro = {
            "edad": random.randint(18, 70),
            "ingreso_mensual": round(random.uniform(5000, 50000), 2),
            "monto_credito": round(random.uniform(1000, 200000), 2),
            "score_crediticio": random.randint(300, 850),

            "estado_civil": random.choice(estados_civiles),
            "tipo_empleo": random.choice(tipos_empleo),

            "historial_pagos": [random.choice(["puntual", "retraso"]) for _ in range(5)],
            "direccion": {
                "ciudad": random.choice(["Monterrey", "CDMX", "Guadalajara"]),
                "estado": "Mexico"
            },

            "comentario_cliente": "Cliente con comportamiento variable",
            "observaciones": "Sin observaciones relevantes"
        }

        data.append(registro)

    df = pd.DataFrame(data)
    df.to_csv("clientes_credito.csv", index=False)

    print(f"[{datetime.now()}] Dataset generado con {n} registros")
    return df


# =========================
# 2. CARGAR A MONGODB
# =========================

def cargar_mongodb(df):
    client = MongoClient("mongodb://localhost:27017/")
    db = client["credito_db"]
    collection = db["clientes"]

    collection.delete_many({})  # limpiar antes (para que no se duplique)

    data_dict = df.to_dict("records")
    collection.insert_many(data_dict)

    print(f"[{datetime.now()}] Datos cargados a MongoDB")
    return collection


# =========================
# 3. EXPLORACIÓN MONGODB
# =========================

def explorar_mongodb(collection):
    print("\n--- Exploración MongoDB ---")
    print("Total registros:", collection.count_documents({}))

    print("\nEjemplo de documento:")
    print(collection.find_one())

    print("\nClientes con ingreso > 30000:")
    for doc in collection.find({"ingreso_mensual": {"$gt": 30000}}).limit(3):
        print(doc)


# =========================
# 4. ANÁLISIS EN PYTHON
# =========================

def analisis_python(df):
    print("\n--- Resumen estadístico ---")
    print(df.describe())

    print("\n--- Medidas ---")
    print("Media ingreso:", df["ingreso_mensual"].mean())
    print("Mediana ingreso:", df["ingreso_mensual"].median())
    print("Moda estado civil:", df["estado_civil"].mode()[0])
    print("Desviación estándar ingreso:", df["ingreso_mensual"].std())

    print("\n--- Distribución categórica ---")
    print(df["estado_civil"].value_counts())
    print(df["tipo_empleo"].value_counts())


# =========================
# 5. CRUD
# =========================

def crud(df):
    print("\n--- CRUD ---")

    # CREATE
    nuevo = df.iloc[0].copy()
    df = pd.concat([df, pd.DataFrame([nuevo])], ignore_index=True)
    print("Registro agregado")

    # READ
    print("\nPrimeros registros:")
    print(df.head())

    # UPDATE
    df.loc[0, "edad"] = 99
    print("Edad del primer registro actualizada")

    # DELETE
    df = df.drop(1)
    print("Segundo registro eliminado")

    return df


# =========================
# MAIN
# =========================

if __name__ == "__main__":
    print("=== INICIO DEL PROGRAMA ===")

    df = generar_datos(1000)

    collection = cargar_mongodb(df)

    explorar_mongodb(collection)

    analisis_python(df)

    df = crud(df)

    print("\n=== FIN DEL PROGRAMA ===")