import Foundation

/// Deterministic baseline, identical to repair_v8.rule (V8/V9 strong rule): split on whitespace, join with '，',
/// end with '？' when a question word appears, otherwise '。'. Works offline, never adds words.
enum Punctuate {
  private static let questionWords = ["吗", "呢", "几", "哪", "什么", "怎么", "谁", "多少", "多晚", "能不能", "可不可以"]
  static func rule(_ s: String) -> String {
    let parts = s.split(whereSeparator: { $0.isWhitespace }).map(String.init)
    guard !parts.isEmpty else { return "" }
    var body = parts.joined(separator: "，")
    while let last = body.last, "，,。.!！?？ ".contains(last) { body.removeLast() }
    return body + (questionWords.contains(where: s.contains) ? "？" : "。")
  }
}

/// Character-level diff between what the user typed and a suggestion. Used for highlighting and a readable
/// change summary. It helps the user check; it cannot prove the meaning is unchanged.
enum DiffOp: Equatable {
  case same(String)
  case added(String)
  case removed(String)
  case replaced(String, String)
}

enum TextDiff {
  static func diff(_ a: String, _ b: String) -> [DiffOp] {
    let x = Array(a)
    let y = Array(b)
    let n = x.count
    let m = y.count
    var dp = Array(repeating: Array(repeating: 0, count: m + 1), count: n + 1)
    if n > 0 && m > 0 {
      for i in stride(from: n - 1, through: 0, by: -1) {
        for j in stride(from: m - 1, through: 0, by: -1) {
          dp[i][j] = x[i] == y[j] ? dp[i + 1][j + 1] + 1 : max(dp[i + 1][j], dp[i][j + 1])
        }
      }
    }
    var steps: [(Character, Int)] = []  // 0 same, -1 removed, 1 added
    var i = 0
    var j = 0
    while i < n && j < m {
      if x[i] == y[j] {
        steps.append((x[i], 0))
        i += 1
        j += 1
      } else if dp[i + 1][j] >= dp[i][j + 1] {
        steps.append((x[i], -1))
        i += 1
      } else {
        steps.append((y[j], 1))
        j += 1
      }
    }
    while i < n {
      steps.append((x[i], -1))
      i += 1
    }
    while j < m {
      steps.append((y[j], 1))
      j += 1
    }
    var ops: [DiffOp] = []
    var k = 0
    while k < steps.count {
      if steps[k].1 == 0 {
        var s = ""
        while k < steps.count && steps[k].1 == 0 {
          s.append(steps[k].0)
          k += 1
        }
        ops.append(.same(s))
      } else {
        var del = ""
        var add = ""
        while k < steps.count && steps[k].1 != 0 {
          if steps[k].1 < 0 { del.append(steps[k].0) } else { add.append(steps[k].0) }
          k += 1
        }
        if !del.isEmpty && !add.isEmpty {
          ops.append(.replaced(del, add))
        } else if !del.isEmpty {
          ops.append(.removed(del))
        } else {
          ops.append(.added(add))
        }
      }
    }
    return ops
  }

  private static let marks = Set("，。？！、,.?!；;：:")
  private static func isPunct(_ s: String) -> Bool { !s.isEmpty && s.allSatisfy { marks.contains($0) } }

  /// Plain-language change list, read by VoiceOver and shown under the comparison.
  static func summary(_ ops: [DiffOp]) -> String {
    let afterAll = ops.reduce("") { r, op in
      switch op {
      case .same(let x), .added(let x), .replaced(_, let x): return r + x
      case .removed: return r
      }
    }
    var added: [String] = []
    var removed: [String] = []
    var replaced: [String] = []
    var spaces = 0
    var punct = 0
    func addWords(_ s: String) {
      if isPunct(s) { punct += 1 } else { added.append(s.filter { !marks.contains($0) }) }
    }
    for op in ops {
      switch op {
      case .same: break
      case .added(let s): addWords(s)
      case .removed(let s):
        let t = s.filter { !$0.isWhitespace }
        spaces += s.count - t.count
        if isPunct(t) { punct += 1 } else if !t.isEmpty { removed.append(t) }
      case .replaced(let a, let b):
        let t = a.filter { !$0.isWhitespace && !marks.contains($0) }
        let w = b.filter { !marks.contains($0) }
        spaces += a.filter(\.isWhitespace).count
        if a.contains(where: { marks.contains($0) }) || b.contains(where: { marks.contains($0) }) { punct += 1 }
        if t.isEmpty && !w.isEmpty { added.append(w) } else if w.isEmpty && !t.isEmpty { removed.append(t) } else if t.count > 3 || w.count > 3 || afterAll.contains(t) {
          removed.append(t)
          added.append(w)
        } else if !t.isEmpty {
          replaced.append("「\(t)」改为「\(w)」")
        }
      }
    }
    added = added.filter { !$0.isEmpty }
    var before = ""
    var after = ""
    for op in ops {
      switch op {
      case .same(let x): before += x; after += x
      case .added(let x): after += x
      case .removed(let x): before += x
      case .replaced(let x, let y): before += x; after += y
      }
    }
    before = before.filter { !$0.isWhitespace }
    var moved = removed.filter { after.contains($0) } + added.filter { before.contains($0) }
    removed.removeAll { after.contains($0) }
    added.removeAll { before.contains($0) }
    var seen = Set<String>()
    moved = moved.filter { seen.insert($0).inserted }
    for r in removed {
      for a in added {
        if let c = longestCommon(r, a), c.count >= 2, !moved.contains(where: { $0.contains(c) }) { moved.append(c) }
      }
    }
    var parts: [String] = []
    if !replaced.isEmpty { parts.append("替换：" + replaced.joined(separator: "，")) }
    if !removed.isEmpty { parts.append("删除：" + removed.map { "「\($0)」" }.joined(separator: "、")) }
    if !added.isEmpty { parts.append("新增：" + added.map { "「\($0)」" }.joined(separator: "、")) }
    var minor: [String] = []
    if spaces > 0 { minor.append("去掉 \(spaces) 处空格") }
    if punct > 0 { minor.append("调整 \(punct) 处标点") }
    if !moved.isEmpty { parts.append("位置调整：" + moved.map { "「\($0)」" }.joined(separator: "、")) }
    if !minor.isEmpty { parts.append(minor.joined(separator: "，")) }
    return parts.isEmpty ? "与你写的完全相同。" : parts.joined(separator: "；") + "。"
  }

  private static func longestCommon(_ a: String, _ b: String) -> String? {
    let x = Array(a)
    let y = Array(b)
    var best = (0, 0)
    for i in x.indices {
      for j in y.indices {
        var k = 0
        while i + k < x.count && j + k < y.count && x[i + k] == y[j + k] { k += 1 }
        if k > best.1 { best = (i, k) }
      }
    }
    return best.1 == 0 ? nil : String(x[best.0..<(best.0 + best.1)])
  }

  /// Count of meaning-bearing edits (anything beyond spaces and punctuation).
  static func wordEdits(_ ops: [DiffOp]) -> Int {
    ops.reduce(0) { n, op in
      switch op {
      case .same: return n
      case .added(let s): return n + (isPunct(s) ? 0 : 1)
      case .removed(let s):
        let t = s.filter { !$0.isWhitespace }
        return n + (t.isEmpty || isPunct(t) ? 0 : 1)
      case .replaced(let a, let b):
        let t = a.filter { !$0.isWhitespace && !marks.contains($0) }
        return n + (t.isEmpty && b.allSatisfy { marks.contains($0) } ? 0 : 1)
      }
    }
  }
}

/// Soft waiting policy (2.3.0-beta): 0–3 s normal, 3–10 s keep waiting with an explicit notice, >10 s stop.
/// 10 s is an engineering parameter, not a value validated with users.
struct WaitPolicy {
  enum Stage: Equatable { case normal, late, expired }
  static let soft: Duration = .seconds(3)
  static let hard: Duration = .seconds(10)
  let start: ContinuousClock.Instant
  init(now: ContinuousClock.Instant = .now) { start = now }
  func stage(at now: ContinuousClock.Instant = .now) -> Stage {
    let e = start.duration(to: now)
    return e < Self.soft ? .normal : (e < Self.hard ? .late : .expired)
  }
  /// A result is only usable if it belongs to the current request and arrived before the hard stop.
  func accepts(_ id: UUID, current: UUID?, now: ContinuousClock.Instant = .now) -> Bool {
    id == current && stage(at: now) != .expired
  }
}

struct Suggestion: Equatable {
  let input: String
  let text: String
  let raw: String
  let latency: Double
  let elapsed: Double
}

enum AssistPhase: Equatable {
  case idle
  case working(late: Bool)
  case ready(Suggestion)
  case discarded([String])
  case failed(String)
  case expired
}

struct Trace {
  var file: URL?
  var start = ProcessInfo.processInfo.systemUptime
  static let folder = "Library/Logs/OneVoiceBeta"
  mutating func begin() {
    let dir = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(Self.folder)
    do {
      try FileManager.default.createDirectory(
        at: dir, withIntermediateDirectories: true, attributes: [.posixPermissions: 0o700])
      let url = dir.appendingPathComponent(UUID().uuidString + ".jsonl")
      guard
        FileManager.default.createFile(
          atPath: url.path, contents: nil, attributes: [.posixPermissions: 0o600])
      else { return }
      start = ProcessInfo.processInfo.systemUptime
      file = url
      add("start", Date().ISO8601Format())
      add(
        "version",
        (Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "?") + " "
          + (Bundle.main.bundleIdentifier ?? "?"))
    } catch { file = nil }
  }
  func add(_ action: String, _ value: String = "") {
    guard let file else { return }
    do {
      let h = try FileHandle(forWritingTo: file)
      defer { try? h.close() }
      try h.seekToEnd()
      var data = try JSONSerialization.data(withJSONObject: [
        "action": action, "value": value, "s": ProcessInfo.processInfo.systemUptime - start,
      ])
      data.append(10)
      try h.write(contentsOf: data)
    } catch { NSLog("OneVoice Beta log unavailable") }
  }
}

/// Test fixture: replays outputs recorded from real Spark in the frozen V8/V9 runs (v04, v10, w04 = known meaning change,
/// w06, w19) so AX tests are deterministic. Shown on screen as a fixture; never used without --fixture.
enum Fixture {
  static let recorded: [String: String] = [
    "孙子 生日 礼物 还没买": "我还没给孙子买生日礼物。",
    "帮我 打开 收音机 戏曲台": "帮我打开收音机的戏曲台。",
    "我的手机没点了": "我的手机没电了。",
    "拖鞋 湿了 换一双": "请换一双湿的拖鞋。",
    "扶我 起来 腿软": "请扶我起来，我腿软。",
  ]
}
