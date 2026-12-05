"""Synthetic checks of the standalone stock-profile XML envelope gate."""
from xml.etree import ElementTree as ET
from research_xdf_envelope_05269854 import check

BASE = '''<XDFFORMAT version="1.60"><XDFHEADER><BASEOFFSET offset="0" subtract="0"/>
<REGION startaddress="0x0" size="0x20000"/><CATEGORY index="0x0" name="Other"/>
</XDFHEADER><XDFTABLE uniqueid="0x101"><title>Fixture</title>
<CATEGORYMEM category="1"/><XDFAXIS id="x"><indexcount>1</indexcount><LABEL value="x"/></XDFAXIS>
<XDFAXIS id="y"><indexcount>1</indexcount></XDFAXIS><XDFAXIS id="z"/>
</XDFTABLE></XDFFORMAT>'''


def main():
    cases = [
        ("baseline", BASE, True),
        ("wrong root", BASE.replace("XDFFORMAT", "WRONG"), False),
        ("wrong version", BASE.replace("1.60", "1.50"), False),
        ("duplicate title", BASE.replace("</title>", "</title><title>Other</title>"), False),
        ("duplicate indexcount", BASE.replace("</indexcount>", "</indexcount><indexcount>2</indexcount>", 1), False),
        ("base offset", BASE.replace('offset="0"', 'offset="1"'), False),
        ("region size", BASE.replace("0x20000", "0x40000"), False),
        ("category index", BASE.replace('index="0x0"', 'index="0x1"'), False),
        ("category reference", BASE.replace('category="1"', 'category="0"'), False),
        ("label value", BASE.replace('value="x"', 'value=""'), False),
        ("missing axis", BASE.replace('<XDFAXIS id="z"/>', ''), False),
        ("duplicate ID", BASE.replace("</XDFFORMAT>", '<XDFCONSTANT uniqueid="0x101"><title>Other</title></XDFCONSTANT></XDFFORMAT>'), False),
        ("duplicate header", BASE.replace("</XDFHEADER>", "</XDFHEADER><XDFHEADER/>"), False),
    ]
    for name, xml, expected in cases:
        result = check(ET.fromstring(xml))
        assert result["pass"] == expected, (name, result)
    print(f"{len(cases)}/{len(cases)} PASS")


if __name__ == "__main__":
    main()
