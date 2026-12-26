import Foundation
import PDFKit
import AppKit
let a = CommandLine.arguments
guard a.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else { print("cannot open"); exit(1) }
let out = a[2]
var all = ""
for i in 0..<doc.pageCount {
    guard let p = doc.page(at: i) else { continue }
    all += "\n===== page \(i + 1) =====\n" + (p.string ?? "")
    let b = p.bounds(for: .mediaBox), s: CGFloat = 2.2
    let img = NSImage(size: NSSize(width: b.width * s, height: b.height * s))
    img.lockFocus()
    NSColor.white.setFill(); NSRect(origin: .zero, size: img.size).fill()
    if let ctx = NSGraphicsContext.current?.cgContext { ctx.scaleBy(x: s, y: s); p.draw(with: .mediaBox, to: ctx) }
    img.unlockFocus()
    if let t = img.tiffRepresentation, let r = NSBitmapImageRep(data: t), let png = r.representation(using: .png, properties: [:]) {
        try? png.write(to: URL(fileURLWithPath: "\(out)/p\(i + 1).png"))
    }
}
try? all.write(toFile: "\(out)/text.txt", atomically: true, encoding: .utf8)
print("pages", doc.pageCount, "chars", all.count)
