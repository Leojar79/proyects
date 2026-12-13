import Foundation

struct CoachConfig {
    var name = "Leo"
    var minSpeed = 20.0        // km/h: por debajo, "súbele"
    var maxSpeed = 32.0        // km/h: por encima, "bájale"
    var maxHeartRate = 165     // lpm: por encima, "baja el ritmo"
    var waterEveryMin = 15     // minutos entre recordatorios de agua
    var announceEveryKm = 5.0  // 0 = desactivado
}

/// Reglas del entrenador. Se evalúa con cada actualización de GPS o pulso.
final class CoachEngine: ObservableObject {
    @Published private(set) var running = false
    @Published private(set) var lastMessage = "—"
    @Published private(set) var elapsed: TimeInterval = 0

    var config = CoachConfig()
    private let voice = VoiceCoach()

    private var startDate = Date()
    private var lastCheck = Date.distantPast
    private var lastSpeech: [String: Date] = [:]
    private var outOfRangeSince: [String: Date] = [:]
    private var lastWater = Date()
    private var lastKmAnnounced = 0.0

    private let speechCooldown: TimeInterval = 60    // no repetir el mismo aviso antes de 1 min
    private let sustain: TimeInterval = 10           // segundos fuera de rango antes de avisar

    func start() {
        running = true
        startDate = Date()
        lastWater = Date()
        lastKmAnnounced = 0
        lastSpeech = [:]
        outOfRangeSince = [:]
        say("Listo \(config.name), empezamos. Voy a ir avisándote.", key: "start", force: true)
    }

    func stop(distanceKm: Double) {
        guard running else { return }
        running = false
        let min = Int(Date().timeIntervalSince(startDate) / 60)
        say("Entrenamiento terminado. \(String(format: "%.1f", distanceKm)) kilómetros en \(min) minutos. Buen trabajo, \(config.name).",
            key: "end", force: true)
    }

    func evaluate(speedKmh: Double, distanceKm: Double, bpm: Int?) {
        guard running else { return }
        let now = Date()
        guard now.timeIntervalSince(lastCheck) >= 1 else { return }
        lastCheck = now
        elapsed = now.timeIntervalSince(startDate)

        // Velocidad (solo si ya vas en movimiento)
        if speedKmh > 3 {
            condition("slow", active: speedKmh < config.minSpeed, now: now,
                      text: "\(config.name), vas a \(Int(speedKmh)) kilómetros por hora. Súbele al ritmo.")
            condition("fast", active: speedKmh > config.maxSpeed, now: now,
                      text: "\(config.name), vas a \(Int(speedKmh)) kilómetros por hora. Bájale un poco al ritmo.")
        } else {
            outOfRangeSince["slow"] = nil
            outOfRangeSince["fast"] = nil
        }

        // Pulso
        if let bpm {
            condition("hr", active: bpm > config.maxHeartRate, now: now,
                      text: "Pulso en \(bpm). Está alto, baja el ritmo y respira.")
        }

        // Agua
        if config.waterEveryMin > 0,
           now.timeIntervalSince(lastWater) >= Double(config.waterEveryMin) * 60 {
            lastWater = now
            say("\(config.name), toma agua.", key: "water", force: true)
        }

        // Kilómetros
        if config.announceEveryKm > 0,
           distanceKm - lastKmAnnounced >= config.announceEveryKm {
            lastKmAnnounced = (distanceKm / config.announceEveryKm).rounded(.down) * config.announceEveryKm
            say("Llevas \(String(format: "%.0f", lastKmAnnounced)) kilómetros.", key: "km", force: true)
        }
    }

    /// Avisa solo si la condición se mantiene `sustain` segundos y respeta el enfriamiento.
    private func condition(_ key: String, active: Bool, now: Date, text: String) {
        guard active else { outOfRangeSince[key] = nil; return }
        let since = outOfRangeSince[key] ?? now
        outOfRangeSince[key] = since
        if now.timeIntervalSince(since) >= sustain {
            say(text, key: key, force: false)
        }
    }

    private func say(_ text: String, key: String, force: Bool) {
        let now = Date()
        if !force, let last = lastSpeech[key], now.timeIntervalSince(last) < speechCooldown { return }
        if !force, voice.isSpeaking { return }
        lastSpeech[key] = now
        lastMessage = text
        voice.speak(text)
    }
}
