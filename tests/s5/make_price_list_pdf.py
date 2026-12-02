"""Write tests/s5/sources/price-list-2027.pdf: a one-page fictional price list (step S5).

Standard library only. Run once; the PDF is committed. Re-running gives the same bytes.

    python tests/s5/make_price_list_pdf.py
"""

from pathlib import Path

OUT = Path(__file__).resolve().parent / "sources" / "price-list-2027.pdf"

LINES = [
    (20, "10x Test Co bouldering gym"),
    (16, "Price list 2027"),
    (11, "Valid from 1 January 2027. All prices include tax."),
    (11, ""),
    (13, "Entry"),
    (11, "Day pass: $20"),
    (11, "10-visit pass: $170, valid 12 months from purchase"),
    (11, "Monthly unlimited: $79 a month"),
    (11, "Annual unlimited: $790 a year"),
    (11, "Students and seniors: 20% off the day pass and the 10-visit pass, with ID."),
    (11, "Not on monthly or annual memberships."),
    (11, ""),
    (13, "Sessions"),
    (11, "Intro session (1 hour with a coach): $35, includes shoes and that day's entry"),
    (11, "Kids' session (1 hour, ages 6 to 12, booked online): $22"),
    (11, ""),
    (13, "Extras"),
    (11, "Shoe rental: $5"),
    (11, "Chalk, one bag: $3"),
    (11, ""),
    (9, "10-visit passes bought before 1 January 2027 keep their price and their 12 months."),
    (9, "Memberships move to the new price at the first renewal after 1 January 2027."),
]


def escape(text):
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def content():
    ops, y = ["BT"], 780
    for size, text in LINES:
        y -= size + 9
        ops.append(f"/F1 {size} Tf 1 0 0 1 60 {y} Tm ({escape(text)}) Tj")
    ops.append("ET")
    return "\n".join(ops).encode("latin-1")


def build():
    stream = content()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        b"<< /Title (Price list 2027) /Producer (10x-brain tests) >>",
    ]
    # The second line marks the file as binary, as real PDFs do. It isn't valid UTF-8.
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R /Info 6 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1, xref)
    return bytes(out)


if __name__ == "__main__":
    OUT.write_bytes(build())
    print(OUT)
