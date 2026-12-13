import Foundation
import CoreLocation

/// Velocidad y distancia por el GPS del iPhone.
final class LocationTracker: NSObject, ObservableObject, CLLocationManagerDelegate {
    @Published private(set) var speedKmh: Double = 0
    @Published private(set) var distanceKm: Double = 0
    @Published private(set) var authorized = true

    var onUpdate: (() -> Void)?

    private let manager = CLLocationManager()
    private var last: CLLocation?
    private var smoothed: Double = 0

    override init() {
        super.init()
        manager.delegate = self
        manager.desiredAccuracy = kCLLocationAccuracyBest
        manager.activityType = .otherNavigation
        manager.distanceFilter = kCLDistanceFilterNone
        manager.allowsBackgroundLocationUpdates = true
        manager.pausesLocationUpdatesAutomatically = false
        manager.showsBackgroundLocationIndicator = true
    }

    func start() {
        distanceKm = 0
        speedKmh = 0
        smoothed = 0
        last = nil
        manager.requestWhenInUseAuthorization()
        manager.startUpdatingLocation()
    }

    func stop() {
        manager.stopUpdatingLocation()
    }

    func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) {
        switch manager.authorizationStatus {
        case .denied, .restricted: authorized = false
        case .authorizedWhenInUse:
            authorized = true
            manager.requestAlwaysAuthorization()
        default: authorized = true
        }
    }

    func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        for loc in locations where loc.horizontalAccuracy >= 0 && loc.horizontalAccuracy < 50 {
            if let prev = last {
                let d = loc.distance(from: prev)
                if d < 200 { distanceKm += d / 1000 }
            }
            last = loc
            let kmh = max(loc.speed, 0) * 3.6
            // Suavizado para que un bache de GPS no dispare avisos falsos.
            smoothed = smoothed == 0 ? kmh : (smoothed * 0.7 + kmh * 0.3)
            speedKmh = smoothed < 1 ? 0 : smoothed
        }
        onUpdate?()
    }
}
