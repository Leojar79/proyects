# Coach Ciclista

App de iPhone que te habla por los audífonos mientras montas en bici:
velocidad (GPS del iPhone) + pulso (Garmin Forerunner por Bluetooth) + avisos de voz.

## 1. Preparar el reloj
En el Forerunner: **Ajustes → Sensores y accesorios → Frecuencia cardíaca de muñeca → Transmitir
frecuencia cardíaca** (el nombre puede variar un poco según el modelo).
Mientras transmite, el reloj no se conecta a otras apps de pulso; ciérralas si hace falta.

## 2. Crear el proyecto en tu Mac
Opción A (rápida, con XcodeGen):
```bash
brew install xcodegen
cd CoachCiclista
xcodegen
open CoachCiclista.xcodeproj
```
Opción B (manual): en Xcode crea una app iOS (SwiftUI, iOS 17), borra los archivos de ejemplo,
arrastra `Sources/*.swift`, reemplaza el Info.plist por el de esta carpeta
(o añade las mismas claves) y en *Signing & Capabilities* añade **Background Modes**:
Audio, Uses Bluetooth LE accessories, Location updates.

## 3. Instalar
1. En Xcode: target → Signing & Capabilities → elige tu Apple ID como Team.
2. Conecta el iPhone, actívalo como destino y pulsa Run.
3. En el iPhone: Ajustes → General → VPN y gestión de dispositivos → confiar en tu perfil.
   (Si es la primera vez, activa el *Modo desarrollador* en Ajustes → Privacidad y seguridad.)

## 4. Usar
Pon los audífonos, abre la app, ajusta tus rangos y pulsa **Iniciar entrenamiento**.
Acepta los permisos de Bluetooth y ubicación (elige "Permitir siempre" para que siga con la pantalla bloqueada).

## Avisos incluidos
- Velocidad baja/alta sostenida 10 s → "súbele" / "bájale" (máx. 1 vez por minuto).
- Pulso por encima de tu máximo.
- Agua cada N minutos.
- Kilómetros recorridos cada N km.

## Pendiente / ideas
- Zonas de pulso y entrenamientos por intervalos.
- Frases variadas con Claude.
- Cadencia/potencia con sensores BLE.
