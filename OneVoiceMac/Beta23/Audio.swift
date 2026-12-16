import AVFoundation
import CoreAudio
import SwiftUI

private final class PCM: @unchecked Sendable {
  private var samples = Data()
  private var rate: UInt32 = 22050
  func consume(_ b: AVAudioPCMBuffer) -> Data? {
    let n = Int(b.frameLength)
    if n > 0 {
      rate = UInt32(b.format.sampleRate)
      if let p = b.floatChannelData?[0] {
        var values = (0..<n).map { Int16(max(-1, min(1, p[$0])) * 32767).littleEndian }
        values.withUnsafeMutableBytes { samples.append(contentsOf: $0) }
      } else if let p = b.int16ChannelData?[0] {
        samples.append(Data(bytes: p, count: n * 2))
      }
      return nil
    }
    var d = Data("RIFF".utf8)
    func put<T: FixedWidthInteger>(_ value: T) {
      var v = value.littleEndian
      d.append(Data(bytes: &v, count: MemoryLayout<T>.size))
    }
    put(UInt32(samples.count + 36))
    d.append(Data("WAVEfmt ".utf8))
    put(UInt32(16))
    put(UInt16(1))
    put(UInt16(1))
    put(rate)
    put(rate * 2)
    put(UInt16(2))
    put(UInt16(16))
    d.append(Data("data".utf8))
    put(UInt32(samples.count))
    d.append(samples)
    return d
  }
}
private actor Renderer {
  private var engine: AVSpeechSynthesizer?
  func render(_ text: String, deliver: @escaping @Sendable (Data) -> Void) {
    guard !Task.isCancelled else { return }
    let synth = AVSpeechSynthesizer()
    let pcm = PCM()
    let u = AVSpeechUtterance(string: text)
    engine = synth
    u.voice = AVSpeechSynthesisVoice(language: "zh-CN")
    synth.write(u) { buffer in
      if let b = buffer as? AVAudioPCMBuffer, let data = pcm.consume(b) { deliver(data) }
    }
  }
  func cancel() {
    engine?.stopSpeaking(at: .immediate)
    engine = nil
  }
}
func defaultOutput() -> String {
  var address = AudioObjectPropertyAddress(
    mSelector: kAudioHardwarePropertyDefaultOutputDevice, mScope: kAudioObjectPropertyScopeGlobal,
    mElement: kAudioObjectPropertyElementMain)
  var id: AudioDeviceID = 0
  var size = UInt32(MemoryLayout.size(ofValue: id))
  guard
    AudioObjectGetPropertyData(
      AudioObjectID(kAudioObjectSystemObject), &address, 0, nil, &size, &id) == noErr
  else { return "unknown" }
  address.mSelector = kAudioObjectPropertyName
  var label: Unmanaged<CFString>?
  size = UInt32(MemoryLayout.size(ofValue: label))
  guard AudioObjectGetPropertyData(id, &address, 0, nil, &size, &label) == noErr, let label else {
    return "device \(id)"
  }
  return label.takeRetainedValue() as String
}
@MainActor final class SpeechOutput: NSObject, ObservableObject, AVAudioPlayerDelegate {
  @Published var message = ""
  @Published var active = false
  private var renderer: Renderer?
  private var monitor: Task<Void, Never>?
  private var player: AVAudioPlayer?
  private var ticket = UUID()
  private var trace = Trace()
  private var peak: Float = -160
  func speak(_ text: String, trace record: Trace) {
    stop()
    let id = ticket
    let worker = Renderer()
    renderer = worker
    trace = record
    active = true
    message = "已确认，准备声音…"
    Task {
      await worker.render(text) { [weak self] data in
        Task { @MainActor in
          guard let self, self.ticket == id, self.player == nil else { return }
          self.play(data)
        }
      }
    }
    monitor = Task {
      try? await Task.sleep(for: .seconds(20))
      if !Task.isCancelled && ticket == id && player == nil { end(false) }
    }
  }
  private func play(_ data: Data) {
    monitor?.cancel()
    do {
      guard data.count > 44 else {
        end(false)
        return
      }
      let p = try AVAudioPlayer(data: data)
      player = p
      p.delegate = self
      p.isMeteringEnabled = true
      peak = -160
      if let url = trace.file {
        let wav = url.deletingPathExtension().appendingPathExtension("wav")
        do {
          try data.write(to: wav, options: .withoutOverwriting)
          trace.add("audio", wav.lastPathComponent)
        } catch { trace.add("audioWriteFailed") }
        trace.add("routeBefore", defaultOutput())
      }
      guard p.play() else {
        end(false)
        return
      }
      trace.add("playStarted", "duration=\(p.duration) clock=\(p.deviceCurrentTime)")
      message = "正在朗读…"
      monitor = Task {
        let endTime = Date().addingTimeInterval(p.duration + 5)
        while !Task.isCancelled && player === p {
          p.updateMeters()
          peak = max(peak, p.peakPower(forChannel: 0))
          if Date() > endTime {
            end(false)
            break
          }
          try? await Task.sleep(for: .milliseconds(30))
        }
      }
    } catch { end(false) }
  }
  private func end(_ ok: Bool) {
    trace.add(
      ok ? "playFinished" : "playError", "peakDBFS=\(peak) clock=\(player?.deviceCurrentTime ?? 0)")
    if trace.file != nil { trace.add("routeAfter", defaultOutput()) }
    trace.file = nil
    stop()
    message = ok ? "系统已完成朗读。" : "播放失败，请检查系统声音。"
  }
  func stop() {
    ticket = UUID()
    monitor?.cancel()
    player?.stop()
    player = nil
    if let renderer { Task { await renderer.cancel() } }
    renderer = nil
    trace.add("stopped")
    trace.file = nil
    active = false
    message = ""
  }
  nonisolated func audioPlayerDidFinishPlaying(_ player: AVAudioPlayer, successfully flag: Bool) {
    let id = ObjectIdentifier(player)
    Task { @MainActor in if let p = self.player, ObjectIdentifier(p) == id { self.end(flag) } }
  }
}
