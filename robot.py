import os
import sys
import csv
import time
import pyautogui
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

sys.stdout.reconfigure(encoding="utf-8")
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.8

CARPETA_PROYECTO = r"C:/n8n"
RUTA_CSV = os.path.join(CARPETA_PROYECTO, "datos_nasa.csv")
os.makedirs(CARPETA_PROYECTO, exist_ok=True)

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 15)
url_sitio = "https://mantistcy.cl/llamadasapinasa/"
datos_extraidos = []

try:
    driver.get(url_sitio)
    print("[OK] Abriendo mantistcy.cl/llamadasapinasa/")
    time.sleep(2)

    # 1. Ingresar término de búsqueda y consultar
    input_element = wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='text']"))
    )
    input_element.clear()
    input_element.send_keys("Earth")

    # Hacer clic en el botón "Consultar Servidores NASA"
    btn_consultar = driver.find_element(By.CSS_SELECTOR, "button")
    btn_consultar.click()
    print("[OK] Consulta enviada. Esperando tabla de resultados...")

    # 2. Esperar a que aparezcan las filas de la tabla
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "table tbody tr")))
    time.sleep(2)

    # Captura de pantalla con PyAutoGUI de la tabla cargada
    ruta_captura = os.path.join(CARPETA_PROYECTO, "evidencia_tabla_mantis.png")
    pyautogui.screenshot(ruta_captura)
    print(f"[OK] Captura PyAutoGUI guardada en: {ruta_captura}")

    # 3. Extraer las 4 columnas exactas de cada fila de la tabla
    filas = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")

    for idx, fila in enumerate(filas):
        celdas = fila.find_elements(By.TAG_NAME, "td")
        if len(celdas) >= 4:
            titulo = celdas[0].text.strip()
            nasa_id = celdas[1].text.strip()
            fecha_creacion = celdas[2].text.strip()
            centro = celdas[3].text.strip()

            if nasa_id:
                datos_extraidos.append({
                    "ID": idx + 1,
                    "Titulo": titulo,
                    "NASA_ID": nasa_id,
                    "Fecha_Creacion": fecha_creacion,
                    "Centro": centro
                })

    # 4. Guardar CSV limpio con la columna NASA_ID lista para n8n
    with open(RUTA_CSV, mode="w", newline="", encoding="utf-8") as archivo:
        fieldnames = ["ID", "Titulo", "NASA_ID", "Fecha_Creacion", "Centro"]
        writer = csv.DictWriter(archivo, fieldnames=fieldnames)
        writer.writeheader()
        if datos_extraidos:
            writer.writerows(datos_extraidos)

    print(f"[ÉXITO] Se extrajeron {len(datos_extraidos)} registros con NASA_ID en: {RUTA_CSV}")

except Exception as e:
    print(f"[ERROR CRÍTICO] Falla en bot_pagina_mantis: {e}")
    sys.exit(1)
finally:
    driver.quit()