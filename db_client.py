import json
from typing import Optional, Dict, Any
from supabase import create_client, Client


def cargar_configuracion() -> Optional[Dict[str, Any]]:
    """Lee el archivo secrets.json"""
    try:
        with open('secrets.json', 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        print("Error: No se encuentra el archivo secrets.json")
        return None


def get_supabase_client() -> Client:
    """Crea y devuelve el cliente de conexión a Supabase"""
    config = cargar_configuracion()

    if not config:
        raise Exception("No se pudo cargar la configuración.")

    url = config['supabase']['project_url']
    key = config['supabase']['api_key']

    # Inicializamos el cliente (El 'Camarero' del PDF)
    client = create_client(url, key)
    return client
