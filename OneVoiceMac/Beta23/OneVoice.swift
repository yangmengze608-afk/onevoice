import SwiftUI

@main
struct OneVoiceBetaApp: App {
  var body: some Scene {
    Window("OneVoice Beta", id: "main") { ExpressionView() }.defaultSize(width: 760, height: 800)
  }
}

/// Launch options. Everything except the plain launch is for engineering tests and is shown on screen.
struct LaunchOptions {
  let args = ProcessInfo.processInfo.arguments
  func value(_ key: String) -> String? {
    args.first(where: { $0.hasPrefix(key + "=") }).map { String($0.dropFirst(key.count + 1)) }
  }
  var fixture: Bool { args.contains("--fixture") }
  var fixtureDelay: Double { Double(value("--fixture-delay") ?? "") ?? 1 }
  var fixtureError: String? { value("--fixture-error") }
  var testDelay: Double { Double(value("--test-delay") ?? "") ?? 0 }
  var testPort: String? { value("--test-port") }
  var testFault: String? { value("--test-fault") }
  var banner: String? {
    if fixture {
      return "测试夹具 · 回放已记录的 Spark 输出，不连接 Spark、不播放声音"
        + (fixtureDelay != 1 ? " · 延迟 \(fixtureDelay) 秒" : "") + (fixtureError.map { " · 故障 \($0)" } ?? "")
    }
    var parts: [String] = []
    if testDelay > 0 { parts.append("人为加 \(testDelay) 秒延迟（真实 Spark）") }
    if let p = testPort { parts.append("改连端口 \(p)") }
    if let f = testFault { parts.append("注入故障 \(f)") }
    return parts.isEmpty ? nil : "工程测试 · " + parts.joined(separator: " · ")
  }
}

struct ExpressionView: View {
  enum Source: Equatable {
    case original, rule, ai
    var name: String {
      switch self {
      case .original: "原文"
      case .rule: "规则加标点"
      case .ai: "AI 建议"
      }
    }
  }
  enum Screen: Equatable {
    case compose
    case preview(Source, String, editing: Bool)
    case compare(Suggestion, String, editing: Bool, edited: Bool)
  }
  private enum Target: Hashable {
    case context, input, original, rule, assist, show, reviewCancel, editField, confirm
  }

  @State private var context = ""
  @State private var input = ""
  @State private var screen = Screen.compose
  @State private var assist = AssistPhase.idle
  @State private var requestID: UUID?
  @State private var policy: WaitPolicy?
  @State private var request: Task<Void, Never>?
  @State private var ticker: Task<Void, Never>?
  @State private var elapsed = 0.0
  @State private var status = "打字或打几个关键词都可以。原文随时可以直接说。"
  @State private var service = "检查中"
  @State private var serviceOK = false
  @State private var probeID = UUID()
  @State private var pendingFocus: Task<Void, Never>?
  @State private var trace = Trace()
  @StateObject private var speech = SpeechOutput()
  @AccessibilityFocusState private var axFocus: Target?
  @FocusState private var inputFocus: Target?

  private let opts = LaunchOptions()
  private var typed: String { input.trimmingCharacters(in: .whitespacesAndNewlines) }
  private var partner: String { context.trimmingCharacters(in: .whitespacesAndNewlines) }
  private var ruleText: String { Punctuate.rule(typed) }
  private var working: Bool { if case .working = assist { true } else { false } }
  private var canAsk: Bool {
    !typed.isEmpty && typed.count <= 200 && !working && (serviceOK || opts.fixture)
  }

  var body: some View {
    VStack(spacing: 0) {
      header
      Divider()
      ScrollViewReader { scroll in
        ScrollView {
          VStack(alignment: .leading, spacing: 18) {
            if let b = opts.banner {
              Label(b, systemImage: "testtube.2").foregroundStyle(.orange).accessibilityIdentifier("banner")
            }
            switch screen {
            case .compose: composer
            case .preview(let src, let text, let editing): preview(src, text, editing)
            case .compare(let s, let text, let editing, let edited): compare(s, text, editing, edited)
            }
          }.frame(maxWidth: 700, alignment: .leading).padding(22)
        }
        .onChange(of: inputFocus) { _, v in if let v { scroll.scrollTo(v, anchor: .center) } }
      }
      Divider()
      HStack {
        Text(speech.active ? speech.message : status).font(.callout).accessibilityIdentifier("status")
        Spacer()
        Button("停止朗读  ⌘.") { stopSpeech() }.keyboardShortcut(".", modifiers: .command)
          .disabled(!speech.active).accessibilityIdentifier("stop")
      }.padding(14)
    }
    .frame(minWidth: 640, idealWidth: 760, minHeight: 640, idealHeight: 800)
    .task { await probe() }
    .onExitCommand { escape() }
    .onChange(of: speech.message) { _, m in if !m.isEmpty { status = m } }
    .onChange(of: speech.active) { old, new in
      if old && !new {
        trace.add("end")
        trace.file = nil
      }
    }
    .onDisappear {
      invalidate("closed")
      pendingFocus?.cancel()
      speech.stop()
      trace.add("closed")
      trace.file = nil
    }
  }

  // MARK: header

  private var header: some View {
    HStack(spacing: 12) {
      Image(systemName: "text.bubble.fill").font(.largeTitle).foregroundStyle(.teal)
        .accessibilityHidden(true)
      VStack(alignment: .leading, spacing: 2) {
        Text("OneVoice").font(.title.bold()).accessibilityAddTraits(.isHeader)
        Text("少打字，说完整 · AI 辅助，你来决定").font(.callout).foregroundStyle(.secondary)
      }
      Text("2.3 实验版").font(.caption.bold()).padding(.horizontal, 8).padding(.vertical, 3)
        .background(Capsule().fill(Color.orange.opacity(0.18)))
      Spacer()
      Button {
        Task { await probe() }
      } label: {
        Label("Spark · " + service, systemImage: serviceOK ? "checkmark.circle" : "circle.dashed")
      }
      .help("只在你点「AI 帮我整理」时使用本机 Spark；不可用时原文和规则照常。点击重新检查。")
      .accessibilityIdentifier("probe")
      Button(trace.file == nil ? "记录一轮" : "结束记录") {
        if trace.file == nil {
          trace.begin()
          status = trace.file == nil ? "记录创建失败。" : "本机记录中（文字和音频），请只用虚构内容。"
        } else {
          trace.add("end")
          trace.file = nil
          status = "已结束记录。"
        }
      }
      .disabled(speech.active || screen != .compose)
      .help("把这一轮的文字、AI 输出和合成音频保存到本机 ~/Library/Logs/OneVoiceBeta，播放结束后自动停止。")
      .accessibilityIdentifier("trace").keyboardShortcut(",", modifiers: [.command, .shift])
    }.padding(16)
  }

  // MARK: compose

  private var composer: some View {
    VStack(alignment: .leading, spacing: 18) {
      VStack(alignment: .leading, spacing: 6) {
        Text("对方说（选填，只用来理解）").font(.headline).accessibilityAddTraits(.isHeader)
        TextField("例如：鞋怎么了？", text: $context)
          .accessibilityIdentifier("context").focused($inputFocus, equals: .context)
          .accessibilityFocused($axFocus, equals: .context).id(Target.context)
          .onChange(of: context) { _, _ in inputsChanged() }
      }
      VStack(alignment: .leading, spacing: 6) {
        HStack {
          Text("我想说").font(.headline).accessibilityAddTraits(.isHeader)
          Spacer()
          Button("清空") {
            input = ""
            focus(.input)
          }.disabled(input.isEmpty).accessibilityIdentifier("clear")
        }
        TextField("几个关键词也行，例如：雨伞 忘了 拿", text: $input, axis: .vertical).lineLimit(1...4)
          .font(.title3)
          .accessibilityIdentifier("input").focused($inputFocus, equals: .input)
          .accessibilityFocused($axFocus, equals: .input).id(Target.input)
          .onChange(of: input) { _, _ in inputsChanged() }
      }
      choices
      Label("「AI 帮我整理」是实验功能，可能改变你的意思。不要用于紧急求助、用药剂量等重要内容。", systemImage: "exclamationmark.triangle")
        .font(.callout).foregroundStyle(.secondary)
      Text("⌘1 原文 · ⌘2 加标点 · ⇧⌘G AI 整理 · ⌘3 打开 AI 建议 · Esc 返回 · 确认后才会朗读")
        .font(.callout).foregroundStyle(.secondary)
    }
    .textFieldStyle(.roundedBorder).controlSize(.large)
  }

  private var choices: some View {
    VStack(alignment: .leading, spacing: 8) {
      Text("选一句来说").font(.headline).accessibilityAddTraits(.isHeader)
      if typed.isEmpty {
        Text("写下内容后，这里会出现可以直接说的句子。").foregroundStyle(.secondary)
      } else {
        row(.original, typed, key: "1", target: .original, id: "row-original")
        row(.rule, ruleText, key: "2", target: .rule, id: "row-rule")
      }
      aiSlot.padding(.top, 4)
    }
  }

  private func row(_ src: Source, _ text: String, key: Character, target: Target, id: String) -> some View {
    Button {
      open(src, text)
    } label: {
      HStack(alignment: .firstTextBaseline) {
        Text(src == .original ? "原文" : "加标点").font(.callout).foregroundStyle(.secondary)
          .frame(width: 52, alignment: .leading)
        Text(text).frame(maxWidth: .infinity, alignment: .leading)
        Text("⌘" + String(key)).font(.caption.monospaced()).foregroundStyle(.secondary)
      }.frame(minHeight: 44).padding(.horizontal, 12).contentShape(Rectangle())
    }
    .buttonStyle(CardStyle())
    .keyboardShortcut(KeyEquivalent(key), modifiers: .command)
    .accessibilityLabel(src == .original ? "原文，\(text)" : "规则只加标点，不改字，\(text)")
    .accessibilityIdentifier(id)
    .focusable(interactions: .edit).focused($inputFocus, equals: target)
    .accessibilityFocused($axFocus, equals: target).id(target)
  }

  /// Fixed position below the two deterministic rows. Content changes in place; nothing above it ever moves.
  @ViewBuilder private var aiSlot: some View {
    VStack(alignment: .leading, spacing: 8) {
      switch assist {
      case .idle:
        Button {
          ask()
        } label: {
          Label("AI 帮我整理（实验）", systemImage: "wand.and.stars").frame(minHeight: 32)
        }
        .buttonStyle(.bordered).disabled(!canAsk).accessibilityIdentifier("assist")
        .keyboardShortcut("g", modifiers: [.command, .shift])
        .focused($inputFocus, equals: .assist).accessibilityFocused($axFocus, equals: .assist).id(Target.assist)
        .help(serviceOK || opts.fixture ? "把零散的词、错别字整理成一句完整的话，你核对后才会说出。" : "Spark 当前不可用，原文和规则照常。")
        Text("把零散的词、错别字整理成完整的话。结果放在这里，不会替换你写的字，也不会自动朗读。")
          .font(.callout).foregroundStyle(.secondary)
      case .working(let late):
        HStack {
          ProgressView().controlSize(.small)
          Text(
            late
              ? "AI 仍在整理（\(Int(elapsed)) 秒）。可以继续等，也可以先用上面的原文或加标点。最多等 10 秒。"
              : String(format: "AI 整理中… %.1f 秒。上面的句子可以直接用。", elapsed)
          ).accessibilityIdentifier("ai-progress")
          Spacer()
          Button("取消 AI") { cancelAI() }.accessibilityIdentifier("cancel-ai")
            .keyboardShortcut("k", modifiers: [.command, .shift])
        }
      case .ready(let s):
        Button {
          openCompare(s)
        } label: {
          Label("AI 建议已就绪 · 打开核对", systemImage: "checkmark.bubble").frame(minHeight: 32)
        }
        .buttonStyle(.borderedProminent).accessibilityIdentifier("show")
        .keyboardShortcut("3", modifiers: .command)
        .focused($inputFocus, equals: .show).accessibilityFocused($axFocus, equals: .show).id(Target.show)
        Text(String(format: "用时 %.1f 秒。打开后可以对照原文逐字核对。", s.elapsed)).font(.callout).foregroundStyle(.secondary)
      case .discarded(let reasons):
        Text("AI 的结果没通过自动检查（\(explain(reasons))），已舍弃。原文和加标点不受影响。")
          .accessibilityIdentifier("ai-discarded")
        retryButton
      case .failed(let e):
        Text("Spark \(serviceLabel(e))，这次没有 AI 建议。原文和加标点照常可用。").accessibilityIdentifier("ai-failed")
        retryButton
      case .expired:
        Text("AI 超过 10 秒没有完成，已停止等待。原文和加标点照常可用。").accessibilityIdentifier("ai-expired")
        retryButton
      }
    }
    .padding(12).frame(maxWidth: .infinity, alignment: .leading)
    .background(RoundedRectangle(cornerRadius: 10).strokeBorder(Color.secondary.opacity(0.35), style: StrokeStyle(dash: [5, 4])))
    .accessibilityElement(children: .contain).accessibilityLabel("AI 整理区").accessibilityIdentifier("ai-slot")
  }

  private var retryButton: some View {
    Button("再试一次") {
      Task {
        await probe()
        assist = .idle
        ask()
      }
    }.disabled(typed.isEmpty).accessibilityIdentifier("retry")
  }

  private func explain(_ reasons: [String]) -> String {
    let words = reasons.map { r -> String in
      if r.hasPrefix("number") { return "数字可能变了" }
      if r == "negation" { return "否定词可能丢了" }
      if r.hasPrefix("direction") { return "「帮我」等方向可能变了" }
      if r.hasPrefix("echo") { return "混入了对方的话" }
      if r == "self_request" { return "出现了「请我」" }
      if r == "length" { return "长度异常" }
      return "生成没有正常结束"
    }
    return Array(NSOrderedSet(array: words)).compactMap { $0 as? String }.joined(separator: "、")
  }

  // MARK: preview of original / rule

  private func preview(_ src: Source, _ text: String, _ editing: Bool) -> some View {
    VStack(alignment: .leading, spacing: 14) {
      Text(editing ? "修改这句话" : "确认要说的话").font(.title2).accessibilityAddTraits(.isHeader)
      Text("来源：\(src.name)").foregroundStyle(.secondary).accessibilityIdentifier("preview-source")
      Button("取消，回到原位置") { back() }
        .accessibilityIdentifier("review-cancel").id(Target.reviewCancel)
        .accessibilityFocused($axFocus, equals: .reviewCancel).focusable(interactions: .edit)
        .focused($inputFocus, equals: .reviewCancel)
      if editing {
        editField(text)
      } else {
        Text(text).font(.title).textSelection(.enabled).accessibilityIdentifier("preview-text").padding(.vertical, 6)
        HStack {
          Button("确认并朗读") { confirm(text, src) }.buttonStyle(.borderedProminent)
            .accessibilityIdentifier("confirm-speak").keyboardShortcut(.return, modifiers: [.command, .shift])
          Button("修改") { beginEdit() }.keyboardShortcut("e", modifiers: [.command, .shift])
            .accessibilityIdentifier("edit")
        }
      }
      Text("Esc 取消 · ⇧⌘E 修改 · ⇧⌘↩ 确认并朗读").foregroundStyle(.secondary)
    }.controlSize(.large)
    .accessibilityElement(children: .contain).accessibilityAddTraits(.isModal)
    .accessibilityAction(.escape) { escape() }
  }

  private func editField(_ text: String) -> some View {
    VStack(alignment: .leading, spacing: 8) {
      TextField("修改后的句子", text: Binding(get: { currentText }, set: { setText($0) }), axis: .vertical)
        .textFieldStyle(.roundedBorder).font(.title3)
        .accessibilityIdentifier("edit-field").id(Target.editField)
        .focused($inputFocus, equals: .editField).accessibilityFocused($axFocus, equals: .editField)
      Button("完成修改") { finishEdit() }.keyboardShortcut(.return, modifiers: .command)
        .accessibilityIdentifier("finish-edit")
    }
  }

  // MARK: compare (AI suggestion vs what the user typed)

  private func compare(_ s: Suggestion, _ text: String, _ editing: Bool, _ edited: Bool) -> some View {
    let ops = TextDiff.diff(s.input, text)
    return VStack(alignment: .leading, spacing: 14) {
      HStack {
        Text(editing ? "修改 AI 建议" : "核对 AI 建议").font(.title2).accessibilityAddTraits(.isHeader)
        Text("实验").font(.caption.bold()).padding(.horizontal, 6).padding(.vertical, 2)
          .background(Capsule().fill(Color.orange.opacity(0.18)))
      }
      Label("AI 可能改变你的意思。请逐字核对，确认是你想说的再朗读。不要用于紧急求助、用药剂量等重要内容。", systemImage: "exclamationmark.triangle.fill")
        .padding(10).frame(maxWidth: .infinity, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 8).fill(Color.orange.opacity(0.12)))
        .accessibilityIdentifier("warning")
      Button("不要这个建议，返回") { rejectAI() }.accessibilityIdentifier("reject-ai")
        .focused($inputFocus, equals: .reviewCancel).accessibilityFocused($axFocus, equals: .reviewCancel)
        .id(Target.reviewCancel).focusable(interactions: .edit)
      VStack(alignment: .leading, spacing: 4) {
        Text("你写的").font(.headline)
        Text(highlight(ops, side: .before)).font(.title3).textSelection(.enabled)
          .accessibilityLabel("你写的：\(s.input)").accessibilityIdentifier("compare-original")
      }
      VStack(alignment: .leading, spacing: 4) {
        Text(edited ? "你改过的句子" : "AI 建议").font(.headline)
        if editing {
          editField(text)
        } else {
          Text(highlight(ops, side: .after)).font(.title).textSelection(.enabled)
            .accessibilityLabel((edited ? "你改过的句子：" : "AI 建议：") + text).accessibilityIdentifier("compare-suggestion")
        }
      }
      VStack(alignment: .leading, spacing: 4) {
        Text("改动").font(.headline)
        Text(TextDiff.summary(ops)).accessibilityIdentifier("diff-summary")
        HStack(spacing: 14) {
          legend("新增", .green)
          legend("替换", .orange)
          legend("删除（划线）", .red)
        }.font(.caption).foregroundStyle(.secondary).accessibilityHidden(true)
      }
      if !editing {
        Label("AI 可能改变原意。朗读前请核对上方将要说出的完整文字。", systemImage: "exclamationmark.triangle")
          .font(.callout.weight(.semibold))
          .fixedSize(horizontal: false, vertical: true)
          .accessibilityIdentifier("confirm-meaning-warning")
        HStack {
          Button(edited ? "确认并朗读改过的句子" : "确认并朗读这句") { confirm(text, .ai) }.buttonStyle(.borderedProminent)
            .accessibilityIdentifier("confirm-speak").keyboardShortcut(.return, modifiers: [.command, .shift])
            .disabled(text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
          Button("修改") { beginEdit() }.keyboardShortcut("e", modifiers: [.command, .shift]).accessibilityIdentifier("edit")
          Button("改用我的原文") { useOriginal(s) }.accessibilityIdentifier("use-original")
            .keyboardShortcut("1", modifiers: .command)
        }
      }
      Text("Esc 不要建议 · ⇧⌘E 修改 · ⌘1 改用原文 · ⇧⌘↩ 确认并朗读").foregroundStyle(.secondary)
    }.controlSize(.large)
    .accessibilityElement(children: .contain).accessibilityAddTraits(.isModal)
    .accessibilityAction(.escape) { escape() }
  }

  private func legend(_ name: String, _ color: Color) -> some View {
    HStack(spacing: 4) {
      RoundedRectangle(cornerRadius: 2).fill(color.opacity(0.35)).frame(width: 14, height: 10)
      Text(name)
    }
  }

  private enum Side { case before, after }
  private func highlight(_ ops: [DiffOp], side: Side) -> AttributedString {
    var out = AttributedString()
    func piece(_ s: String, _ color: Color?, strike: Bool = false) {
      var a = AttributedString(s)
      if let color { a.backgroundColor = color.opacity(0.35) }
      if strike { a.strikethroughStyle = .single }
      if color != nil && !strike { a.underlineStyle = .single }
      out += a
    }
    for op in ops {
      switch (op, side) {
      case (.same(let s), _): piece(s, nil)
      case (.added(let s), .after): piece(s, .green)
      case (.removed(let s), .before): piece(s.replacingOccurrences(of: " ", with: "␣"), .red, strike: true)
      case (.replaced(let a, _), .before): piece(a.replacingOccurrences(of: " ", with: "␣"), .red, strike: true)
      case (.replaced(_, let b), .after): piece(b, .orange)
      default: break
      }
    }
    return out
  }

  // MARK: state helpers

  private var currentText: String {
    switch screen {
    case .preview(_, let t, _), .compare(_, let t, _, _): t
    case .compose: ""
    }
  }

  private func setText(_ t: String) {
    switch screen {
    case .preview(let s, _, true): screen = .preview(s, t, editing: true)
    case .compare(let s, _, true, _): screen = .compare(s, t, editing: true, edited: true)
    default: break
    }
  }

  private func beginEdit() {
    switch screen {
    case .preview(let s, let t, _): screen = .preview(s, t, editing: true)
    case .compare(let s, let t, _, let e): screen = .compare(s, t, editing: true, edited: e)
    case .compose: return
    }
    trace.add("edit")
    focus(.editField)
  }

  private func finishEdit() {
    switch screen {
    case .preview(let s, let t, true): screen = .preview(s, t, editing: false)
    case .compare(let s, let t, true, _): screen = .compare(s, t, editing: false, edited: t != s.text)
    default: return
    }
    trace.add("edited", currentText)
    status = "已修改，请再次确认。还没有朗读。"
    focus(.reviewCancel)
  }

  private func escape() {
    switch screen {
    case .compose: if working { cancelAI() }
    case .preview(_, _, true), .compare(_, _, true, _): finishEdit()
    case .preview: back()
    case .compare: rejectAI()
    }
  }

  /// Any edit to what the user typed or to the partner context makes an in-flight or ready AI result stale.
  private func inputsChanged() {
    switch assist {
    case .idle: return
    case .working: invalidate("inputChanged")
    default: invalidate("inputChangedDiscard")
    }
    status = "内容改了，之前的 AI 结果已作废。"
  }

  private func invalidate(_ why: String) {
    if requestID != nil || assist != .idle { trace.add("assistInvalidated", why) }
    ticker?.cancel()
    ticker = nil
    request?.cancel()
    request = nil
    requestID = nil
    policy = nil
    assist = .idle
  }

  // MARK: Spark

  private func probe() async {
    let ticket = UUID()
    probeID = ticket
    if opts.fixture {
      service = "测试夹具"
      serviceOK = true
      return
    }
    service = "检查中"
    var payload: [String: Any] = ["probe": "yes"]
    if let p = opts.testPort { payload["port"] = p }
    let r = try? await SharedSpark.call(payload)
    guard ticket == probeID else { return }
    serviceOK = r != nil && r?.error == nil
    service = r == nil ? "离线" : serviceLabel(r?.error)
  }

  private func serviceLabel(_ error: String?) -> String {
    switch error {
    case nil: "可用"
    case "busy": "正被实验占用"
    case "timeout": "超时"
    case "runtime": "缺少 Python"
    case "model": "模型不符"
    case "integrity": "冻结文件校验失败"
    default: "离线"
    }
  }

  private func ask() {
    guard canAsk else { return }
    invalidate("restart")
    let id = UUID()
    let start = WaitPolicy()
    requestID = id
    policy = start
    elapsed = 0
    assist = .working(late: false)
    status = "AI 正在整理。原文和加标点可以直接用。"
    let text = typed
    var payload: [String: Any] = ["input": text, "ctx": partner.isEmpty ? [] : [partner]]
    if let p = opts.testPort { payload["port"] = p }
    if opts.testFault == "exception" { payload["fault"] = "exception" }
    trace.add("assistRequest", String(decoding: (try? JSONSerialization.data(withJSONObject: payload)) ?? Data(), as: UTF8.self))
    trace.add("ruleShown", ruleText)
    ticker = Task { @MainActor in
      while !Task.isCancelled && requestID == id {
        elapsed = Double(start.start.duration(to: .now).components.seconds)
          + Double(start.start.duration(to: .now).components.attoseconds) / 1e18
        switch start.stage() {
        case .normal: break
        case .late:
          if assist == .working(late: false) {
            assist = .working(late: true)
            trace.add("assistLate", "3")
            if screen == .compose {
              AccessibilityNotification.Announcement("AI 仍在整理，可以继续等，也可以直接用原文。").post()
            }
          }
        case .expired:
          expire(id)
          return
        }
        try? await Task.sleep(for: .milliseconds(200))
      }
    }
    let o = opts
    request = Task { @MainActor in
      let reply: SharedSpark.Reply
      if o.fixture {
        try? await Task.sleep(for: .seconds(o.fixtureDelay))
        switch o.fixtureError {
        case "guard"?: reply = .init(raw: "夹具：被守卫拦下的输出", text: "夹具：被守卫拦下的输出", guardReasons: ["negation"], error: "guard")
        case let e?: reply = .init(error: e)
        case nil:
          let out = Fixture.recorded[text] ?? Punctuate.rule(text)
          reply = .init(raw: out, text: out, phrases: [out], latency: o.fixtureDelay)
        }
      } else {
        if o.testDelay > 0 { try? await Task.sleep(for: .seconds(o.testDelay)) }
        if Task.isCancelled { return }
        reply = (try? await SharedSpark.call(payload)) ?? .init(error: "cancelled")
      }
      receive(reply, id: id, input: text)
    }
  }

  private func receive(_ r: SharedSpark.Reply, id: UUID, input: String) {
    let took = elapsedNow()
    guard let policy, policy.accepts(id, current: requestID) else {
      trace.add("assistStale", r.text ?? r.error ?? "")
      return
    }
    ticker?.cancel()
    ticker = nil
    request = nil
    requestID = nil
    trace.add("assistRaw", r.raw ?? "")
    trace.add("assistLatency", String(format: "model=%.3f wall=%.3f", r.latency ?? -1, took))
    if let e = r.error {
      trace.add("assistFailure", e + " " + (r.guardReasons ?? []).joined(separator: ","))
      if e == "guard" {
        assist = .discarded(r.guardReasons ?? [])
        status = "AI 结果没通过自动检查，已舍弃。"
      } else {
        if ["busy", "offline", "model", "runtime", "integrity"].contains(e) {
          serviceOK = false
          service = serviceLabel(e)
        }
        assist = .failed(e)
        status = "Spark \(serviceLabel(e))，原文和加标点照常可用。"
      }
      return
    }
    guard let text = r.phrases?.first, !text.isEmpty else {
      assist = .failed("offline")
      return
    }
    let s = Suggestion(input: input, text: text, raw: r.raw ?? text, latency: r.latency ?? 0, elapsed: took)
    assist = .ready(s)
    trace.add("assistReady", text)
    if screen == .compose {
      status = "AI 建议已就绪，按 ⌘3 或「打开核对」查看。"
      AccessibilityNotification.Announcement("AI 建议已就绪").post()
    }
  }

  private func elapsedNow() -> Double {
    guard let policy else { return 0 }
    let d = policy.start.duration(to: .now)
    return Double(d.components.seconds) + Double(d.components.attoseconds) / 1e18
  }

  private func expire(_ id: UUID) {
    guard requestID == id else { return }
    trace.add("assistTimeout", "10")
    request?.cancel()
    request = nil
    requestID = nil
    ticker = nil
    assist = .expired
    status = "AI 超过 10 秒，已停止等待。原文和加标点照常可用。"
  }

  private func cancelAI() {
    trace.add("assistCancel")
    invalidate("userCancel")
    status = "已取消 AI。原文和加标点可以直接用。"
    focus(.input)
  }

  // MARK: navigation

  private func open(_ src: Source, _ text: String) {
    guard !text.isEmpty else { return }
    speech.stop()
    screen = .preview(src, text, editing: false)
    trace.add("preview", src.name + "：" + text)
    status = "等待确认，还没有朗读。" + (working ? " AI 仍在后台整理，不会打断你。" : "")
    focus(.reviewCancel)
  }

  private func openCompare(_ s: Suggestion) {
    guard s.input == typed else {
      invalidate("staleOnOpen")
      return
    }
    speech.stop()
    screen = .compare(s, s.text, editing: false, edited: false)
    let ops = TextDiff.diff(s.input, s.text)
    trace.add("compareShown", s.text)
    trace.add("diffSummary", TextDiff.summary(ops))
    status = "请对照核对，还没有朗读。"
    focus(.reviewCancel)
  }

  private func back() {
    let src: Source? = if case .preview(let s, _, _) = screen { s } else { nil }
    screen = .compose
    trace.add("cancel")
    status = "已取消，没有朗读。"
    focus(src == .rule ? .rule : .original)
  }

  private func rejectAI() {
    screen = .compose
    trace.add("rejectAI")
    invalidate("userRejected")
    status = "已放弃 AI 建议。你写的内容没有变。"
    focus(.assist)
  }

  private func useOriginal(_ s: Suggestion) {
    trace.add("useOriginalInstead")
    screen = .preview(.original, s.input, editing: false)
    status = "改用原文，等待确认，还没有朗读。"
    focus(.reviewCancel)
  }

  private func confirm(_ text: String, _ src: Source) {
    let t = text.trimmingCharacters(in: .whitespacesAndNewlines)
    guard !t.isEmpty else { return }
    trace.add("confirmed", src.name + "：" + t)
    invalidate("expressionCompleted")
    screen = .compose
    status = opts.fixture ? "测试确认（\(src.name)）：\(t)" : "已确认朗读（\(src.name)）。"
    focus(.input)
    guard !opts.fixture else { return }
    speech.speak(t, trace: trace)
  }

  private func stopSpeech() {
    speech.stop()
    status = "已停止朗读。"
  }

  private func focus(_ target: Target) {
    inputFocus = nil
    axFocus = nil
    pendingFocus?.cancel()
    pendingFocus = Task { @MainActor in
      try? await Task.sleep(for: .milliseconds(125))
      guard !Task.isCancelled else { return }
      inputFocus = target
      axFocus = target
    }
  }
}

struct CardStyle: ButtonStyle {
  func makeBody(configuration: Configuration) -> some View {
    configuration.label
      .background(
        RoundedRectangle(cornerRadius: 10).fill(
          configuration.isPressed ? Color.accentColor.opacity(0.25) : Color.secondary.opacity(0.12))
      )
      .font(.title3)
  }
}
