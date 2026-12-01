import sys
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile


props = ElementTree.parse(Path(__file__).resolve().parents[1] / "Directory.Packages.props")
dependency = props.find(".//PackageVersion[@Include='PdfiumRaster']")
if dependency is None:
    sys.exit("Directory.Packages.props is missing the PdfiumRaster dependency.")
expected = dependency.attrib["Version"]

for package in sys.argv[1:]:
    with ZipFile(package) as archive:
        (nuspec,) = [name for name in archive.namelist() if name.endswith(".nuspec") and "/" not in name]
        manifest = ElementTree.fromstring(archive.read(nuspec))
    ranges = [node.get("version", "") for node in manifest.findall(".//{*}dependency[@id='PdfiumRaster']")]
    if not ranges or any(value.replace(" ", "") != expected.replace(" ", "") for value in ranges):
        sys.exit(f"{package}: expected PdfiumRaster {expected}, found {ranges}.")
