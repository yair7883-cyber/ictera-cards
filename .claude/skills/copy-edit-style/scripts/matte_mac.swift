import Foundation
import Vision
import CoreImage
import AppKit
// usage: seg inDir outDir   (PNG frames in, grayscale mask PNGs out)
let a = CommandLine.arguments
let inDir = URL(fileURLWithPath: a[1]), outDir = URL(fileURLWithPath: a[2])
let files = try! FileManager.default.contentsOfDirectory(atPath: inDir.path).filter{$0.hasSuffix(".png")}.sorted()
let ctx = CIContext()
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
for f in files {
  let src = CIImage(contentsOf: inDir.appendingPathComponent(f))!
  let h = VNImageRequestHandler(ciImage: src, options: [:])
  try! h.perform([req])
  let pb = req.results!.first!.pixelBuffer
  var m = CIImage(cvPixelBuffer: pb)
  m = m.transformed(by: CGAffineTransform(scaleX: src.extent.width/m.extent.width, y: src.extent.height/m.extent.height))
  let cg = ctx.createCGImage(m, from: src.extent)!
  let rep = NSBitmapImageRep(cgImage: cg)
  try! rep.representation(using: .png, properties: [:])!.write(to: outDir.appendingPathComponent(f))
}
print("done", files.count)
