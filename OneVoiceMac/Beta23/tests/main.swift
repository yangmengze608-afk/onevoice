import Foundation
// Unit checks for OneVoice 2.3.0-beta Core (no UI, no Spark). Run: xcrun swiftc Core.swift tests/main.swift -o /tmp/ov23unit && /tmp/ov23unit tests/rule_parity.json
let pairs = try! JSONDecoder().decode([[String]].self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
for p in pairs { precondition(Punctuate.rule(p[0]) == p[1], "rule parity \(p)") }
// diff + summary
let d1 = TextDiff.diff("我要穿外涛", "我要穿外套。")
precondition(d1 == [.same("我要穿外"), .replaced("涛", "套。")], "\(d1)")
precondition(TextDiff.summary(d1) == "替换：「涛」改为「套」；调整 1 处标点。", TextDiff.summary(d1))
let d2 = TextDiff.diff("雨伞 忘了 拿", "我忘了拿雨伞。")
let s2 = TextDiff.summary(d2)
precondition(s2.contains("新增") && s2.contains("「我」") && TextDiff.wordEdits(d2) > 0, s2)
let d3 = TextDiff.diff("拖鞋 湿了 换一双", "请换一双湿的拖鞋。")
precondition(TextDiff.summary(d3).contains("「请」") && TextDiff.summary(d3).contains("删除"), TextDiff.summary(d3))
precondition(TextDiff.summary(TextDiff.diff("好", "好")) == "与你写的完全相同。")
precondition(TextDiff.wordEdits(TextDiff.diff("牙 疼", "牙，疼。")) == 0)
// rebuild both sides from ops
for (a, b) in [("孙子 生日 礼物 还没买", "我还没给孙子买生日礼物。"), ("", "x"), ("x", ""), ("abc", "abc")] {
  var l = "", r = ""
  for op in TextDiff.diff(a, b) {
    switch op {
    case .same(let s): l += s; r += s
    case .added(let s): r += s
    case .removed(let s): l += s
    case .replaced(let x, let y): l += x; r += y
    }
  }
  precondition(l == a && r == b)
}
// wait policy: 0–3 normal, 3–10 late (result still accepted), >=10 expired; stale ids never accepted
let t0 = ContinuousClock.now, w = WaitPolicy(now: t0), id = UUID()
precondition(w.stage(at: t0.advanced(by: .milliseconds(2999))) == .normal)
precondition(w.stage(at: t0.advanced(by: .seconds(3))) == .late)
precondition(w.accepts(id, current: id, now: t0.advanced(by: .milliseconds(9999))))
precondition(!w.accepts(id, current: id, now: t0.advanced(by: .seconds(10))))
precondition(!w.accepts(id, current: UUID(), now: t0))
precondition(!w.accepts(id, current: nil, now: t0))
print("PASS rule parity \(pairs.count) inputs vs repair_v8.rule, diff/summary, reconstruction, 2999ms/3s/9999ms/10s policy, stale ids")
