import Foundation
import Vision
if CommandLine.arguments.count == 3 {
 let q = VNDetectRectanglesRequest()
 q.minimumSize = 0.38
 q.minimumAspectRatio = 0.36
 q.maximumObservations = 6
 q.minimumConfidence = 0.75
 q.quadratureTolerance = 22
 do {
 try VNImageRequestHandler(url:URL(fileURLWithPath:CommandLine.arguments[1]),options:[:]).perform([q])
 let boxes = (q.results ?? []).map { box in
 [box.topLeft,box.topRight,box.bottomRight,box.bottomLeft].map { [Double($0.x),1-Double($0.y)] }
 }
 FileHandle.standardOutput.write(try JSONSerialization.data(withJSONObject:boxes))
 exit(0)
 } catch {exit(1)}
}
let r = VNRecognizeTextRequest()
r.recognitionLevel = .accurate
r.recognitionLanguages = ["pt-BR","en-US"]
r.usesLanguageCorrection = false
r.minimumTextHeight = 0.006
do {
 try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1]), options: [:]).perform([r])
 let rows = (r.results ?? []).compactMap { o -> [String:Any]? in
 guard let t = o.topCandidates(1).first else {return nil}
 return ["text":t.string,"confidence":t.confidence,"x":o.boundingBox.minX,"y":1-o.boundingBox.midY,
         "h":o.boundingBox.height,"span":o.boundingBox.width]
 }
 FileHandle.standardOutput.write(try JSONSerialization.data(withJSONObject:rows))
} catch {print(error); exit(1)}
