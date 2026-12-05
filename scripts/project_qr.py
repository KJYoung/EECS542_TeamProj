"""Rebuild the project URL QR code with ReportLab (standard QR, ECC M)."""
from reportlab.graphics.barcode.qrencoder import QRCode, QRErrorCorrectLevel
from build_figures import save, rect
q = QRCode(4, QRErrorCorrectLevel.M)
q.addData("https://hongzefu.github.io/motionmem/")
q.make()
width = q.getModuleCount() + 8
squares = [rect(0,0,width,width,"white")]
for r in range(width-8):
    for c in range(width-8):
        if q.isDark(r,c):
            squares.append(rect(c+4,r+4,1,1,"#00274c"))
save("project-qr", width, width, "MotionMEM project and videos", squares)
