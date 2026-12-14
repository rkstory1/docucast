import Vision
import AppKit
for p in CommandLine.arguments.dropFirst() {
  guard let i = NSImage(contentsOfFile: p), let c = i.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
  let r = VNRecognizeTextRequest(); r.recognitionLevel = .accurate; r.usesLanguageCorrection = false
  try? VNImageRequestHandler(cgImage: c).perform([r])
  let t = (r.results ?? []).compactMap { $0.topCandidates(1).first }.filter { $0.confidence > 0.4 }.map { $0.string }
  print((p as NSString).lastPathComponent, t)
}
