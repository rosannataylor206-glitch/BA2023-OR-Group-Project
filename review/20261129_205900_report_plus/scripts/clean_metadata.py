from pathlib import Path
import datetime,hashlib,json,shutil,zipfile,xml.etree.ElementTree as ET
RUN=Path(__file__).resolve().parents[1];E=RUN/'evidence';path=RUN/'Lunar_Colony_Report_Plus.docx'
def sha(x):return hashlib.sha256(x).hexdigest()
before=path.read_bytes();archive=E/'Report_candidate6.docx'
if archive.exists():raise RuntimeError('Refusing to replace frozen archive')
shutil.copyfile(path,archive)
with zipfile.ZipFile(path)as z:
    infos=z.infolist();members={i.filename:z.read(i.filename)for i in infos}
ns={'cp':'http://schemas.openxmlformats.org/package/2006/metadata/core-properties','dc':'http://purl.org/dc/elements/1.1/','dcterms':'http://purl.org/dc/terms/','xsi':'http://www.w3.org/2001/XMLSchema-instance'}
for k,v in ns.items():ET.register_namespace(k,v)
root=ET.fromstring(members['docProps/core.xml']);old={k:root.find(k,ns).text for k in ['dcterms:created','dcterms:modified','cp:lastModifiedBy']}
now=datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z')
root.find('dcterms:created',ns).text=now;root.find('dcterms:modified',ns).text=now;root.find('cp:lastModifiedBy',ns).text=''
members['docProps/core.xml']=ET.tostring(root,encoding='utf-8',xml_declaration=True)
temp=RUN/'metadata_clean.tmp.docx'
with zipfile.ZipFile(temp,'w')as z:
    for info in infos:z.writestr(info,members[info.filename])
with zipfile.ZipFile(archive)as z,zipfile.ZipFile(temp)as q:
    changed=[n for n in z.namelist()if z.read(n)!=q.read(n)]
    assert set(z.namelist())==set(q.namelist())and changed==['docProps/core.xml'],changed
temp.replace(path)
record={'from_candidate':'candidate6','to_candidate':'candidate7','before_sha256':sha(before),'after_sha256':sha(path.read_bytes()),'changed_package_members':changed,
 'old':old,'new':{'created':now,'modified':now,'lastModifiedBy':''},'scope':'Only default-template dates and automatically populated profile metadata. Every body/style/media/relationship/field member is byte-identical. Must render the final DOCX read-only and rebind the independent review.'}
(E/'metadata_cleanup.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:record[k]for k in ['after_sha256','changed_package_members','new']},ensure_ascii=False))
