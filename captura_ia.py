import cv2
import os



clase = "buena" # Cambia a "correcta" para la otra clase
directorio = f"dataset_tuercas/{clase}"

if not os.path.exists(directorio):
    os.makedirs(directorio)


cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
count = len(os.listdir(directorio)) 

print(f"Capturando para: {clase.upper()}")
print("Presiona 's' para guardar | 'q' para salir")

while True:
    ret, frame = cap.read()
    if not ret: break
    
    cv2.imshow('Captura para IA', frame)
    
    key = cv2.waitKey(1)
    if key == ord('s'):
        nombre = f"{directorio}/tuerca_{count}.jpg"
        cv2.imwrite(nombre, frame)
        print(f"Foto {count} guardada en {clase}")
        count += 1
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()