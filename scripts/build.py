"""Generate a static site and exact-Unicode page manifest; standard library only."""
import json
import re
import shutil
import struct
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF_NAME = 'FFS_Catalog_2027.pdf'


def collect_pages():
    """Pages are the img/*.png files ending in _NN; any export name or version works."""
    pages = {}
    prefixes = set()
    for path in (ROOT / 'img').glob('*.png'):
        match = re.fullmatch(r'(.+)_(\d{2,})\.png', unicodedata.normalize('NFC', path.name))
        if not match:
            raise ValueError(f'Nombre sin número de página: {path.name}')
        prefixes.add(match[1])
        number = int(match[2])
        if number in pages:
            raise ValueError(f'Página duplicada: {number}')
        data = path.read_bytes()
        if data[:8] != b'\x89PNG\r\n\x1a\n':
            raise ValueError(f'PNG inválido: {path.name}')
        width, height = struct.unpack('>II', data[16:24])
        pages[number] = {'src': path.relative_to(ROOT).as_posix(), 'width': width, 'height': height}
    if len(prefixes) > 1:
        raise ValueError(f'Hay imágenes de exportaciones distintas en img/: {", ".join(sorted(prefixes))}')
    if not pages or sorted(pages) != list(range(1, max(pages) + 1)):
        raise ValueError('Las páginas deben ser consecutivas desde 01, sin huecos.')
    return [pages[n] for n in sorted(pages)]


def find_pdf():
    """The single PDF in the project root, published under a stable name."""
    pdfs = sorted(ROOT.glob('*.pdf'))
    if len(pdfs) != 1:
        raise ValueError(f'Debe haber exactamente un PDF en la raíz del proyecto; hay {len(pdfs)}.')
    if pdfs[0].read_bytes()[:5] != b'%PDF-':
        raise ValueError(f'PDF inválido: {pdfs[0].name}')
    return pdfs[0]


def build():
    pages = collect_pages()
    pdf = find_pdf()
    (ROOT / 'pages.json').write_text(json.dumps(pages, ensure_ascii=False, indent=2) + '\n')
    output = ROOT / '_site'
    if output.exists():
        shutil.rmtree(output)
    (output / 'img').mkdir(parents=True)
    # Keep internal review copy in source only.
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    (output / 'index.html').write_text(re.sub(r'<!-- internal-review\b.*?-->', '', html, flags=re.DOTALL), encoding='utf-8')
    for name in ('styles.css', 'app.js', 'pages.json'):
        shutil.copy2(ROOT / name, output / name)
    shutil.copytree(ROOT / 'vendor', output / 'vendor')
    for page in pages:
        shutil.copy2(ROOT / page['src'], output / page['src'])
    shutil.copy2(pdf, output / PDF_NAME)
    (output / '.nojekyll').touch()
    print(f'Sitio generado: {len(pages)} páginas en _site/')


if __name__ == '__main__':
    build()
