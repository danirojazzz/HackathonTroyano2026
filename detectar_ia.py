import cv2
import tensorflow as tf
import numpy as np
from supabase import create_client, Client
import time
import serial

# --- 1. CONFIGURACIÓN ARDUINO ---
try:
    arduino = serial.Serial('COM9', 9600, timeout=1)
    time.sleep(2) 
    print("Conexión establecida. Sistema listo.")
except Exception as e:
    print(f"Error Arduino: {e}")
    arduino = None

# --- 2. CONFIGURACIÓN SUPABASE ---
SUPABASE_URL = "https://gobpacvckzgrdvpfgeoq.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImdvYnBhY3Zja3pncmR2cGZnZW9xIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc3NjA5MjI1NSwiZXhwIjoyMDkxNjY4MjU1fQ.FK9DIYNKoNy0_n6nyUzw-MZFMOR8XoEoaF0gikSDczE" 
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# --- 3. CARGAR MODELO ---
model = tf.keras.models.load_model('modelo_tuercas_v1.keras')
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)



print("--- SISTEMA MICRON EYE INICIADO ---")
print("Coloca la tuerca en la marca de inicio.")

try:
    while True:
        # --- PASO 1: DETECCIÓN EN POSICIÓN INICIAL ---
        # La banda está detenida. Esperamos a que el usuario ponga la pieza.
        print("\n[ESPERA] Coloca la tuerca y espera 2 segundos...")
        time.sleep(2.0) # Tiempo para que quites la mano

        ret, frame = cap.read()
        
        if not ret: continue

        # IA Analiza la pieza quieta en el inicio
        img_ia = cv2.resize(frame, (224, 224))
        img_ia = img_ia / 255.0
        img_ia = np.expand_dims(img_ia, axis=0)
        prediccion = model.predict(img_ia, verbose=0)[0][0]
        
        resultado = "Correcta" if prediccion < 0.5 else "Defectuosa"
        confianza = (1 - prediccion) * 100 if resultado == "Correcta" else prediccion * 100
        
        print(f"[IA] Pieza detectada como: {resultado}")

        # --- PASO 2: GUARDAR EN NUBE ---
        try:
            supabase.table("clasificacion").insert({
                "id_linea": 1,
                "resultado_ia": resultado,
                "probabilidad": float(confianza / 100)
            }).execute()
        except: print("Error al subir a Supabase")

        # --- PASO 3: RECORRIDO DE LA BANDA ---
        if arduino:
            print("[BANDA] Transportando pieza...")
            arduino.write(b'M') # Encender banda
            
            # TIEMPO CRÍTICO: ¿Cuánto tarda la tuerca en llegar de la cámara al servo?
            # Ajusta este número (ejemplo: 3.5 segundos)
            tiempo_transporte = 4.0 
            time.sleep(tiempo_transporte)

            # --- PASO 4: ACCIÓN DEL SERVO ---
            # --- PASO 4: ACCIÓN Y REGISTRO ---
            if resultado == "Correcta" and arduino:
                tiempo_transporte = 2.0  
                print(f"-> Pieza OK. Transportando por {tiempo_transporte}s...")
                time.sleep(tiempo_transporte) 
                
                print("-> Activando Servo.")
                arduino.write(b'1') 
                time.sleep(7.0)
            else:
                print("[SERVO] Pieza defectuosa. Dejando pasar a descarte.")
                arduino.write(b'0') # Se mantiene cerrado
            
            # --- PASO 5: FINALIZAR CICLO ---
            arduino.write(b'S') # Detener banda para la siguiente pieza
            print("[OK] Ciclo terminado. Banda detenida.")

        # Pausa de cortesía antes de pedir la siguiente tuerca
        print("Esperando 3 segundos para reiniciar...")
        #time.sleep(1.0)

        if cv2.waitKey(1) & 0xFF == ord('q'): break

except KeyboardInterrupt:
    print("Saliendo...")
finally:
    if arduino: 
        arduino.write(b'S')
        arduino.close()
    cap.release()
    cv2.destroyAllWindows()