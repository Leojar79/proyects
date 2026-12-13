import SwiftUI

struct ContentView: View {
    @StateObject private var hr = HeartRateMonitor()
    @StateObject private var gps = LocationTracker()
    @StateObject private var coach = CoachEngine()

    @AppStorage("name") private var name = "Leo"
    @AppStorage("minSpeed") private var minSpeed = 20.0
    @AppStorage("maxSpeed") private var maxSpeed = 32.0
    @AppStorage("maxHR") private var maxHR = 165
    @AppStorage("waterMin") private var waterMin = 15
    @AppStorage("kmEvery") private var kmEvery = 5.0

    var body: some View {
        NavigationStack {
            Form {
                Section("En vivo") {
                    row("Velocidad", String(format: "%.1f km/h", gps.speedKmh))
                    row("Distancia", String(format: "%.2f km", gps.distanceKm))
                    row("Pulso", hr.bpm.map { "\($0) lpm" } ?? "—")
                    row("Tiempo", format(coach.elapsed))
                    row("Reloj", hr.status)
                    if !gps.authorized {
                        Text("Activa el permiso de ubicación en Ajustes.").foregroundStyle(.red)
                    }
                    Text("Último aviso: \(coach.lastMessage)").font(.footnote).foregroundStyle(.secondary)
                }

                Section {
                    Button(action: toggle) {
                        Text(coach.running ? "Terminar entrenamiento" : "Iniciar entrenamiento")
                            .frame(maxWidth: .infinity).font(.headline)
                    }
                    .tint(coach.running ? .red : .green)
                    .buttonStyle(.borderedProminent)
                }

                Section("Configuración") {
                    TextField("Tu nombre", text: $name)
                    Stepper("Velocidad mínima: \(Int(minSpeed)) km/h", value: $minSpeed, in: 5...60, step: 1)
                    Stepper("Velocidad máxima: \(Int(maxSpeed)) km/h", value: $maxSpeed, in: 5...80, step: 1)
                    Stepper("Pulso máximo: \(maxHR) lpm", value: $maxHR, in: 100...220, step: 5)
                    Stepper("Agua cada: \(waterMin) min (0 = no)", value: $waterMin, in: 0...60, step: 5)
                    Stepper("Avisar cada: \(Int(kmEvery)) km (0 = no)", value: $kmEvery, in: 0...20, step: 1)
                }
                .disabled(coach.running)
            }
            .navigationTitle("Coach Ciclista")
        }
        .onAppear {
            let update = {
                coach.evaluate(speedKmh: gps.speedKmh, distanceKm: gps.distanceKm, bpm: hr.bpm)
            }
            gps.onUpdate = update
            hr.onUpdate = update
        }
    }

    private func toggle() {
        if coach.running {
            coach.stop(distanceKm: gps.distanceKm)
            gps.stop()
            hr.stop()
            UIApplication.shared.isIdleTimerDisabled = false
        } else {
            coach.config = CoachConfig(name: name.isEmpty ? "ciclista" : name,
                                       minSpeed: minSpeed, maxSpeed: maxSpeed,
                                       maxHeartRate: maxHR, waterEveryMin: waterMin,
                                       announceEveryKm: kmEvery)
            gps.start()
            hr.start()
            coach.start()
            UIApplication.shared.isIdleTimerDisabled = true
        }
    }

    private func row(_ label: String, _ value: String) -> some View {
        HStack { Text(label); Spacer(); Text(value).monospacedDigit().foregroundStyle(.secondary) }
    }

    private func format(_ t: TimeInterval) -> String {
        let s = Int(t)
        return String(format: "%d:%02d:%02d", s / 3600, (s % 3600) / 60, s % 60)
    }
}
