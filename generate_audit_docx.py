import zipfile
import xml.sax.saxutils as saxutils
import os

from generate_reference_audit import records, headers

def create_audit_docx(filename):
    def p(text, bold=False, italic=False, size=22, space_after=100, align='both'):
        b_tag = "<w:b/>" if bold else ""
        i_tag = "<w:i/>" if italic else ""
        jc_tag = f'<w:jc w:val="{align}"/>' if align else ""
        spacing_tag = f'<w:spacing w:after="{space_after}" w:line="260" w:lineRule="auto"/>'
        r_pr = f'<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>{b_tag}{i_tag}<w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr>'
        return f'''<w:p>
          <w:pPr>{jc_tag}{spacing_tag}</w:pPr>
          <w:r>{r_pr}<w:t xml:space="preserve">{saxutils.escape(text)}</w:t></w:r>
        </w:p>'''

    def p_styled(runs, space_after=100, align='left', indent_left=0, indent_hanging=0):
        jc_tag = f'<w:jc w:val="{align}"/>' if align else ""
        ind_tag = f'<w:ind w:left="{indent_left}" w:hanging="{indent_hanging}"/>' if indent_left or indent_hanging else ""
        spacing_tag = f'<w:spacing w:after="{space_after}" w:line="260" w:lineRule="auto"/>'
        
        runs_xml = []
        for r_text, r_bold, r_italic, r_size, r_color in runs:
            b_tag = "<w:b/>" if r_bold else ""
            i_tag = "<w:i/>" if r_italic else ""
            c_tag = f'<w:color w:val="{r_color}"/>' if r_color else ""
            r_pr = f'<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>{b_tag}{i_tag}{c_tag}<w:sz w:val="{r_size}"/><w:szCs w:val="{r_size}"/></w:rPr>'
            runs_xml.append(f'''<w:r>{r_pr}<w:t xml:space="preserve">{saxutils.escape(r_text)}</w:t></w:r>''')
            
        return f'''<w:p><w:pPr>{jc_tag}{ind_tag}{spacing_tag}</w:pPr>{''.join(runs_xml)}</w:p>'''

    body = []
    
    # Title & Metadata
    body.append(p("HARP Project — Chapter 2 Reference Audit Report", bold=True, size=32, space_after=160, align='left'))
    body.append(p_styled([
        ("Undergraduate Mechatronics Engineering Final Year Project\n", False, True, 22, "555555"),
        ("Project: ", True, False, 22, "333333"),
        ("HARP (Humanoid Assistive Robotic Platform) — Social & Dynamic Navigation\n", False, False, 22, "333333"),
        ("Audit Scope: ", True, False, 22, "333333"),
        ("All 48 Literature Review References (Publisher-Level Verification)\n", False, False, 22, "333333"),
        ("Status: ", True, False, 22, "333333"),
        ("48 / 48 References Fully Verified (100% Complete)", True, False, 22, "1E7E34")
    ], space_after=200))
    
    body.append(p("Executive Summary", bold=True, size=26, space_after=120, align='left'))
    body.append(p("This document provides the complete publisher-verified audit log for all 48 citations in Chapter 2 (Literature Review). Each citation has been authenticated against primary publisher portals (IEEE Xplore, ScienceDirect/Elsevier, SpringerLink, ACM Digital Library, AAAI Digital Library, Physical Review E / APS, Frontiers in Robotics and AI, SciTePress, and arXiv). Full author rosters (expanding all 'et al.' occurrences), official DOIs, precise volume/issue numbers, and exact page ranges or article numbers have been verified alongside the corresponding claims in the text.", size=22, space_after=160))

    body.append(p("Detailed Reference-by-Reference Audit Ledger", bold=True, size=26, space_after=140, align='left'))

    for r in records:
        body.append(p_styled([
            (f"[{r['Ref No.']}] {r['Title']}", True, False, 24, "1F4E79")
        ], space_after=60))
        
        # Details box / bullet list
        items = [
            ("Final IEEE Citation: ", r["Final IEEE Citation"]),
            ("Authors: ", r["Authors"]),
            ("Year & Venue: ", f"{r['Year']} — {r['Venue']}"),
            ("Publication Type: ", r["Publication Type"]),
            ("DOI / Official URL: ", r["DOI / Official URL"]),
            ("Publisher Verification Source: ", r["Publisher Verification Source"]),
            ("In-Text Location: ", r["In-text Location"]),
            ("Claim Supported?: ", r["Claim Supported?"]),
            ("Action Taken: ", r["Action Taken"]),
            ("Verification Status: ", r["Verification Status"])
        ]
        
        for label, val in items:
            val_color = "1E7E34" if label == "Verification Status: " and val == "VERIFIED" else "333333"
            body.append(p_styled([
                (f"• {label}", True, False, 20, "444444"),
                (val, False, False, 20, val_color)
            ], space_after=40, indent_left=360))
            
        body.append(p("", size=8, space_after=100))

    # Page setup - A4 with 1 inch margin
    sect_pr = '''<w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>
    </w:sectPr>'''
    
    document_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    {''.join(body)}
    {sect_pr}
  </w:body>
</w:document>'''

    content_types_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''

    rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

    doc_rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''

    styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
        <w:sz w:val="22"/>
        <w:szCs w:val="22"/>
        <w:lang w:val="en-US"/>
      </w:rPr>
    </w:rPrDefault>
    <w:pPrDefault>
      <w:pPr>
        <w:spacing w:line="260" w:lineRule="auto" w:after="100"/>
      </w:pPr>
    </w:pPrDefault>
  </w:docDefaults>
</w:styles>'''

    with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', content_types_xml)
        z.writestr('_rels/.rels', rels_xml)
        z.writestr('word/_rels/document.xml.rels', doc_rels_xml)
        z.writestr('word/document.xml', document_xml)
        z.writestr('word/styles.xml', styles_xml)
    print(f"Generated Audit DOCX: {filename}")

if __name__ == "__main__":
    create_audit_docx("/home/faiza/Punjabi_HARP/REFERENCE_AUDIT_REPORT.docx")
