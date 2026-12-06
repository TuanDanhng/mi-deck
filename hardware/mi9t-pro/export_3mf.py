"""Export the Near-Edge STL set as two standard, geometry-only 3MF plates."""
from pathlib import Path
from struct import iter_unpack, unpack_from
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
NS = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'


def export(name, layout):
    model = ET.Element('model', xmlns=NS, unit='millimeter')
    resources = ET.SubElement(model, 'resources')
    build = ET.SubElement(model, 'build')
    ids, footprints = {}, []
    for source, x, y in layout:
        if source not in ids:
            data = (ROOT / (source + '.stl')).read_bytes()
            assert len(data) == 84 + 50 * unpack_from('<I', data, 80)[0], source
            vertices, triangles = {}, []
            for row in iter_unpack('<12fH', data[84:]):
                triangle = [vertices.setdefault(row[i:i+3], len(vertices)) for i in (3, 6, 9)]
                if len(set(triangle)) == 3:
                    triangles.append(triangle)
            lo = tuple(map(min, zip(*vertices)))
            size = tuple(hi - low for hi, low in zip(map(max, zip(*vertices)), lo))
            ident = str(len(ids) + 1)
            ids[source] = (ident, size)
            obj = ET.SubElement(resources, 'object', id=ident, type='model', name=source)
            mesh = ET.SubElement(obj, 'mesh')
            v, t = ET.SubElement(mesh, 'vertices'), ET.SubElement(mesh, 'triangles')
            for xyz in vertices:
                ET.SubElement(v, 'vertex', dict(zip('xyz', (f'{a-b:.8f}' for a, b in zip(xyz, lo)))))
            for triangle in triangles:
                ET.SubElement(t, 'triangle', dict(zip(('v1', 'v2', 'v3'), map(str, triangle))))
        ident, (w, d, h) = ids[source]
        assert min(x, y) >= 5 and x + w <= 255 and y + d <= 255 and h <= 255, source
        assert all(x >= b + 5 or a >= x + w + 5 or y >= e + 5 or c >= y + d + 5
                   for a, b, c, e in footprints), source
        footprints.append((x, x + w, y, y + d))
        ET.SubElement(build, 'item', objectid=ident, transform=f'1 0 0 0 1 0 0 0 1 {x} {y} 0')
    path = ROOT / (name + '.3mf')
    # ponytail: standard 3MF meshes only; select the printer and process in the slicer.
    with path.open('xb') as file, ZipFile(file, 'w', ZIP_DEFLATED) as pack:
        pack.writestr('[Content_Types].xml', '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        pack.writestr('_rels/.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="/3D/3dmodel.model"/></Relationships>')
        pack.writestr('3D/3dmodel.model', ET.tostring(model, encoding='utf-8', xml_declaration=True))
    with ZipFile(path) as pack:
        assert pack.testzip() is None
        assert len(ET.fromstring(pack.read('3D/3dmodel.model')).findall(f'{{{NS}}}build/{{{NS}}}item')) == len(layout)
    print(path.name, len(layout), 'parts')


if __name__ == '__main__':
    export('Mi9T-Pro-Guard-NearEdge', [('Part_1_Chassis_Guard_Intake', 8, 30),
                                      ('Part_2_Bezel_Near_Edge', 97, 30),
                                      ('Part_3_Handle_x2', 205, 35), ('Part_3_Handle_x2', 205, 130),
                                      ('Mini_Foot_x2', 233, 35), ('Mini_Foot_x2', 233, 130)])
    export('Mi9T-Pro-Guard-NearEdge-Test', [('Test_Quat_Guard_Intake', 20, 121),
                                           ('Test_Mach_Guard_Intake', 125, 121), ('Test_Snap_Near_Edge', 20, 35)])
