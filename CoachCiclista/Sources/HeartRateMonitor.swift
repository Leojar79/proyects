import Foundation
import CoreBluetooth

/// Lee el pulso por Bluetooth (servicio estándar 0x180D).
/// En el Forerunner hay que activar "Transmitir frecuencia cardíaca".
final class HeartRateMonitor: NSObject, ObservableObject {
    @Published private(set) var bpm: Int?
    @Published private(set) var status = "Sin conectar"

    var onUpdate: (() -> Void)?

    private let hrService = CBUUID(string: "180D")
    private let hrMeasurement = CBUUID(string: "2A37")
    private var central: CBCentralManager!
    private var peripheral: CBPeripheral?
    private var wantsScan = false

    override init() {
        super.init()
        central = CBCentralManager(delegate: self, queue: nil)
    }

    func start() {
        wantsScan = true
        startScanIfReady()
    }

    func stop() {
        wantsScan = false
        central.stopScan()
        if let p = peripheral { central.cancelPeripheralConnection(p) }
        peripheral = nil
        bpm = nil
        status = "Sin conectar"
    }

    private func startScanIfReady() {
        guard wantsScan, central.state == .poweredOn, peripheral == nil else { return }
        status = "Buscando reloj…"
        central.scanForPeripherals(withServices: [hrService], options: nil)
    }

    static func parse(_ data: Data) -> Int? {
        guard data.count >= 2 else { return nil }
        let flags = data[0]
        if flags & 0x01 == 0 {
            return Int(data[1])
        } else if data.count >= 3 {
            return Int(UInt16(data[1]) | (UInt16(data[2]) << 8))
        }
        return nil
    }
}

extension HeartRateMonitor: CBCentralManagerDelegate, CBPeripheralDelegate {
    func centralManagerDidUpdateState(_ central: CBCentralManager) {
        switch central.state {
        case .poweredOn: startScanIfReady()
        case .unauthorized: status = "Permiso de Bluetooth denegado"
        case .poweredOff: status = "Bluetooth apagado"
        default: break
        }
    }

    func centralManager(_ central: CBCentralManager, didDiscover peripheral: CBPeripheral,
                        advertisementData: [String: Any], rssi RSSI: NSNumber) {
        self.peripheral = peripheral
        peripheral.delegate = self
        central.stopScan()
        status = "Conectando a \(peripheral.name ?? "reloj")…"
        central.connect(peripheral, options: nil)
    }

    func centralManager(_ central: CBCentralManager, didConnect peripheral: CBPeripheral) {
        status = "Conectado: \(peripheral.name ?? "reloj")"
        peripheral.discoverServices([hrService])
    }

    func centralManager(_ central: CBCentralManager, didDisconnectPeripheral peripheral: CBPeripheral, error: Error?) {
        bpm = nil
        self.peripheral = nil
        status = "Desconectado, reintentando…"
        startScanIfReady()
    }

    func centralManager(_ central: CBCentralManager, didFailToConnect peripheral: CBPeripheral, error: Error?) {
        self.peripheral = nil
        startScanIfReady()
    }

    func peripheral(_ peripheral: CBPeripheral, didDiscoverServices error: Error?) {
        peripheral.services?.forEach {
            peripheral.discoverCharacteristics([hrMeasurement], for: $0)
        }
    }

    func peripheral(_ peripheral: CBPeripheral, didDiscoverCharacteristicsFor service: CBService, error: Error?) {
        service.characteristics?.forEach {
            if $0.uuid == hrMeasurement { peripheral.setNotifyValue(true, for: $0) }
        }
    }

    func peripheral(_ peripheral: CBPeripheral, didUpdateValueFor characteristic: CBCharacteristic, error: Error?) {
        guard characteristic.uuid == hrMeasurement,
              let data = characteristic.value,
              let value = Self.parse(data) else { return }
        bpm = value
        onUpdate?()
    }
}
