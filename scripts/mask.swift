// cutout.swift in.jpg out.png : foreground subject as a transparent PNG (macOS Vision, no model download)
import Foundation
import Vision
import CoreImage
import AppKit
let a = CommandLine.arguments
let url = URL(fileURLWithPath: a[1])
guard let ci = CIImage(contentsOf: url) else { print("bad image"); exit(1) }
let req = VNGenerateForegroundInstanceMaskRequest()
let h = VNImageRequestHandler(ciImage: ci, options: [:])
try h.perform([req])
guard let r = req.results?.first else { print("no subject"); exit(2) }
let buf = try r.generateScaledMaskForImage(forInstances: r.allInstances, from: h)
let out = CIImage(cvPixelBuffer: buf)
let ctx = CIContext()
try ctx.writePNGRepresentation(of: out, to: URL(fileURLWithPath: a[2]), format: .L8, colorSpace: CGColorSpace(name: CGColorSpace.genericGrayGamma2_2)!)
print("ok", a[2], out.extent.size)
