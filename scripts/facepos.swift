// facepos: per still, where each face sits (top, bottom, left, right in % of the frame). Flags TOP (head cut at the top), SIDE, and
// LABEL(text) when a label covers the face. Use: ~/.docucast/bin/facepos out/sheets/_name/*.jpg
import Vision
import Foundation
for p in CommandLine.arguments.dropFirst() {
  let h = VNImageRequestHandler(url: URL(fileURLWithPath: p)), f = VNDetectFaceRectanglesRequest(), t = VNRecognizeTextRequest()
  do { try h.perform([f, t]) } catch { print((p as NSString).lastPathComponent, "FAILED, run it again when nothing is rendering"); continue }
  let faces = (f.results ?? []).filter { $0.boundingBox.height > 0.12 }, txt = t.results ?? []
  var s = faces.isEmpty ? " no large face" : ""
  for x in faces { let b = x.boundingBox
    let top = Int((1 - b.maxY) * 100), bot = Int((1 - b.minY) * 100), l = Int(b.minX * 100), r = Int(b.maxX * 100)
    var m = ""
    if top < 4 { m += " TOP" }
    if l < 1 || r > 99 { m += " SIDE" }
    for q in txt where q.boundingBox.intersects(b) { m += " LABEL(\(q.topCandidates(1).first?.string ?? ""))" }
    s += " [t\(top) b\(bot) l\(l) r\(r)\(m)]" }
  print((p as NSString).lastPathComponent, s)
}
