import os
import sys
import csv
import json
import time
import urllib.request
import pyautogui
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

sys.stdout.reconfigure(encoding="utf-8")
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.8

CARPETA_PROYECTO = r"C:/n8n"
CARPETA_IMAGENES = os.path.join(CARPETA_PROYECTO, "imagenes_descargadas")
RUTA_CSV_IMAGENES = os.path.join(CARPETA_PROYECTO, "datos_imagenes_nasa.csv")

os.makedirs(CARPETA_PROYECTO, exist_ok=True)
os.makedirs(CARPETA_IMAGENES, exist_ok=True)

# Recibe el NASA_ID exacto desde n8n (ej. PIA00342)
nasa_id = sys.argv[1].strip() if len(sys.argv) > 1 and sys.argv[1].strip() else "PIA00342"

def obtener_url_imagen_oficial(nid):
    """Consulta el manifiesto de activos de NASA para obtener la URL .jpg exacta."""
    api_asset = f"https://images-api.nasa.gov/asset/{nid}"
    req = urllib.request.Request(api_asset, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        items = data.get("collection", {}).get("items", [])
        jpgs = [it["href"] for it in items if it.get("href", "").lower().endswith(".jpg")]
        for sufijo in ["~medium.jpg", "~small.jpg", "~orig.jpg", "~thumb.jpg"]:
            for u in jpgs:
                if sufijo in u:
                    return u.replace("http://", "https://")
        if jpgs:
            return jpgs[0].replace("http://", "https://")
    return ""

def descargar_con_cabecera(url, ruta_destino):
    """Descarga el archivo simulando un navegador para evitar bloqueos HTTP 403."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp, open(ruta_destino, "wb") as out:
        out.write(resp.read())

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 15)

try:
    url_imagenes = "https://images.nasa.gov/"
    driver.get(url_imagenes)
    print(f"[OK] Buscando NASA ID '{nasa_id}' en {url_imagenes}")
    time.sleep(3)

    # 1. Escribir el NASA_ID en el buscador con PyAutoGUI
    buscador = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='text'], input[type='search'], input"))
    )
    buscador.click()
    time.sleep(0.5)
    pyautogui.write(nasa_id, interval=0.07)
    pyautogui.press("enter")
    time.sleep(4)

    # 2. Ubicar resultado en la página y abrir su vista de detalle sin intercepción de clic
    titulo_imagen = f"Imagen NASA {nasa_id}"
    url_dom = ""

    try:
        img_resultado = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, f"img[src*='{nasa_id}'], img[src*='images-assets.nasa.gov']"))
        )
        url_dom = img_resultado.get_attribute("src") or ""
        alt_texto = (img_resultado.get_attribute("alt") or "").strip().replace("\n", " ")
        if alt_texto:
            titulo_imagen = alt_texto
        driver.execute_script("arguments[0].click();", img_resultado)
        time.sleep(3)
    except Exception:
        # Si la tarjeta tardó en renderizar, navegar directo a la ficha del NASA_ID
        driver.get(f"https://images.nasa.gov/details/{nasa_id}")
        time.sleep(3)

    # 3. Captura de pantalla con PyAutoGUI de la ficha abierta
    ruta_captura = os.path.join(CARPETA_PROYECTO, f"evidencia_{nasa_id}.png")
    pyautogui.screenshot(ruta_captura)

    # 4. Obtener URL verificada y descargar la imagen .jpg en la carpeta local
    url_descarga = ""
    try:
        url_descarga = obtener_url_imagen_oficial(nasa_id)
    except Exception:
        url_descarga = url_dom.replace("~thumb.jpg", "~medium.jpg").replace("~small.jpg", "~medium.jpg")

    if not url_descarga:
        raise RuntimeError(f"No se encontró una URL de imagen descargable para {nasa_id}")

    ruta_archivo_local = os.path.join(CARPETA_IMAGENES, f"{nasa_id}.jpg")
    descargar_con_cabecera(url_descarga, ruta_archivo_local)
    print(f"[OK] Imagen descargada correctamente en: {ruta_archivo_local}")

    # 5. Guardar resultado en CSV para devolverlo a n8n
    with open(RUTA_CSV_IMAGENES, mode="w", newline="", encoding="utf-8") as archivo:
        fieldnames = ["NASA_ID", "Titulo_Imagen_NASA", "URL_Referencia_Externa", "Ruta_Imagen_Descargada"]
        writer = csv.DictWriter(archivo, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow({
            "NASA_ID": nasa_id,
            "Titulo_Imagen_NASA": titulo_imagen,
            "URL_Referencia_Externa": url_descarga,
            "Ruta_Imagen_Descargada": ruta_archivo_local
        })

    print(f"[ÉXITO] Subproceso completado para {nasa_id}.")

except Exception as e:
    print(f"[ERROR CRÍTICO] Falla al procesar {nasa_id}: {e}")
    sys.exit(1)
finally:
    driver.quit()