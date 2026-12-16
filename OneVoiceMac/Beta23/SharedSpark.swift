import Foundation

/// Talks to the shared local Spark service through the bundled Python bridge.
/// The blocking pipe read runs on a background queue so typing and the basic path are never blocked;
/// cancelling the Swift task terminates the bridge process.
enum SharedSpark {
  struct Reply: Decodable, Sendable {
    var raw: String?
    var text: String?
    var phrases: [String]?
    var guardReasons: [String]?
    var rule: String?
    var latency: Double?
    var error: String?
    enum CodingKeys: String, CodingKey {
      case raw, text, phrases, rule, latency, error
      case guardReasons = "guard"
    }
  }

  static let pythonCandidates = [
    "/Library/Frameworks/Python.framework/Versions/3.13/bin/python3",
    "/opt/homebrew/bin/python3",
    "/usr/local/bin/python3",
  ]

  private final class Box: @unchecked Sendable {
    let process = Process()
  }

  static func call(_ payload: [String: Any]) async throws -> Reply {
    guard
      let py = pythonCandidates.first(where: FileManager.default.isExecutableFile),
      let script = Bundle.main.url(forResource: "bridge", withExtension: "py")
    else { return Reply(error: "runtime") }
    let data = try JSONSerialization.data(withJSONObject: payload)
    let box = Box()
    let p = box.process
    p.executableURL = URL(fileURLWithPath: py)
    p.arguments = ["-IB", script.path]
    let input = Pipe()
    let out = Pipe()
    p.standardInput = input
    p.standardOutput = out
    p.standardError = FileHandle.nullDevice
    try Task.checkCancellation()
    return try await withTaskCancellationHandler {
      try await withCheckedThrowingContinuation { (cont: CheckedContinuation<Reply, Error>) in
        DispatchQueue.global(qos: .userInitiated).async {
          do {
            try p.run()
            try input.fileHandleForWriting.write(contentsOf: data)
            try input.fileHandleForWriting.close()
            let result = out.fileHandleForReading.readDataToEndOfFile()
            p.waitUntilExit()
            if p.terminationReason == .uncaughtSignal {
              cont.resume(returning: Reply(error: p.terminationStatus == SIGALRM ? "timeout" : "cancelled"))
              return
            }
            cont.resume(returning: (try? JSONDecoder().decode(Reply.self, from: result)) ?? Reply(error: "offline"))
          } catch {
            cont.resume(returning: Reply(error: "runtime"))
          }
        }
      }
    } onCancel: {
      if box.process.isRunning { box.process.terminate() }
    }
  }
}
