from pathlib import Path
import collections,json,zipfile
from lxml import etree
R=Path(__file__).resolve().parents[1]
with zipfile.ZipFile(R/'Lunar_Colony_Report_Plus.docx')as z:
    d=etree.fromstring(z.read('word/document.xml'));ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
    names=[x.get('{'+ns['w']+'}name')for x in d.findall('.//w:bookmarkStart',ns)]
    print('bookmarks',len(names),[x for x,n in collections.Counter(names).items()if n>1])
    for m in d.findall('.//m:oMath',ns)[:8]:
        print('MATH', ''.join(m.itertext())[:70], 'SIZES',[(x.tag.split('}')[1],x.attrib)for x in m.iter()if x.tag.split('}')[-1]in ['sz','szCs','ctrlPr']])
