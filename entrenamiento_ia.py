import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras import layers, models
import os 

# RUTA ABSOLUTA 
# Detectamos dónde está este archivo .py actualmente
RUTA_BASE = os.path.dirname(os.path.abspath(__file__))

# Definimos la ruta de la carpeta de fotos y del modelo final
RUTA_DATASET = os.path.join(RUTA_BASE, 'dataset_tuercas')
RUTA_MODELO = os.path.join(RUTA_BASE, 'modelo_tuercas_v1.keras') # Se puede cambiar a .keras

print(f"Buscando fotos en: {RUTA_DATASET}")

# 1. Configurar dimensiones
IMG_SIZE = (224, 224)
BATCH_SIZE = 10

# 2. Preprocesamiento automático para el aumento de datos (data augmentation)
datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    brightness_range=[0.8, 1.2],
    validation_split=0.2 
)

# Usamos RUTA_DATASET (ruta absoluta) aquí para cargar las imágenes y crear el generador de entrenamiento 
train_data = datagen.flow_from_directory(
    RUTA_DATASET,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='binary',
    subset='training'
)

# 3. Cargar MobileNetV2 
base_model = MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights='imagenet')
base_model.trainable = False 

# 4. Añadir la "capa de decisión" al final del modelo
model = models.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dense(1, activation='sigmoid') 
])

# 5. Entrenar el modelo con el generador de datos
model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
model.fit(train_data, epochs=30)

# 6. Se guarda el cerebro principal entrenado para usarlo después en la detección en tiempo real
model.save(RUTA_MODELO)
print(f"¡Modelo guardado con éxito en: {RUTA_MODELO}")