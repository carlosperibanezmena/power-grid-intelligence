import requests
import time
import json

def consultar_api(url, parametros=None, cabeceras=None):

    for i in range(5):

        timer = 2**(i+1)

        try:
            respuesta = requests.get(
                url,
                params=parametros,
                headers=cabeceras,
                timeout=15
            )

            respuesta.raise_for_status()

            

            return respuesta

        except (requests.Timeout, requests.ConnectionError) as error:

            print(f"Error de conexión o timeout: {error}")

            if i < 4:
                time.sleep(timer)

        except requests.HTTPError as error:

            if error.response.status_code == 503:

                print("Servicio no disponible")

                if i < 4:
                    time.sleep(timer)

            elif error.response.status_code == 429:

                espera = int(error.response.headers.get("Retry-After", 60))

                if i < 4:
                    time.sleep(espera)

            else:
                print(f"Error HTTP: {error}")
                return None

        except requests.RequestException as error:
            print(f"Error en la solicitud: {error}")
            return None

    return None



url = "https://apidatos.ree.es/es/datos/demanda/evolucion"

parametros = {
    "start_date": "2026-12-01T00:00",
    "end_date": "2026-12-07T23:59",
    "time_trunc": "day",
    "geo_trunc": "electric_system",
    "geo_limit": "baleares",
    "geo_ids": "8743"
}

cabecera = {"Accept": "application/json"}

respuesta = consultar_api(url,parametros, cabecera)

if respuesta is not None:
    respuesta_json = respuesta.json()
    print(respuesta_json)
else:
    print("No se pudieron obtener los datos")

#Estructura de los datos
#print(json.dumps(respuesta_json, indent=4, ensure_ascii=False))

registro = respuesta_json["included"][0]["attributes"]["values"]

for reg in registro:

    print("La fecha" ,reg.get("datetime"),
    " se consumio", reg.get("value"), "MWh")
    print(respuesta_json["included"][0]["type"])




with open(f"data/raw/demand{reg.get("datetime")[:10]}.json", "w", encoding="utf-8") as archivo:
    json.dump(respuesta_json, archivo, indent=4, ensure_ascii=False)