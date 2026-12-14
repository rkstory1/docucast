import Vision; import AppKit
for p in CommandLine.arguments.dropFirst() {
  guard let i=NSImage(contentsOfFile:p), let cg=i.cgImage(forProposedRect:nil,context:nil,hints:nil) else {continue}
  let r=VNDetectFaceRectanglesRequest(); let h=VNDetectHumanRectanglesRequest(); h.upperBodyOnly=true
  try? VNImageRequestHandler(cgImage:cg).perform([r,h])
  let f=(r.results ?? []).map{Double($0.boundingBox.height)}.max() ?? 0
  print((p as NSString).lastPathComponent, String(format:"%.3f",f), (h.results ?? []).count)
}
