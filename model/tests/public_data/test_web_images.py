"""Tests of the listing of real images, with invented files."""

from warthoth_lab.public_data.list_web_images import list_web_images

_LINKS = "fuente,archivo,pais,grupo_sugerido\nBO1,a.jpeg,BO,BO1-7\nBO1,b.jpeg,BO,BO1-7\nPE1,x/c.jpg,PE,\nEN1,d.jpg,Varios,\n"
_LABELS = "image_filename,num_factura,fecha,monto_total\na.jpeg,7,01/07/2026,\"61,00\"\nb.jpeg,7,01/07/2026,\"61,00\"\n"
_INCLUDED = "archivo,pais_fuente,fuente,url_origen\nimg/J1.png,ES,JW,https://e.com/shop_1.pdf\nimg/J2.png,ES,JW,https://e.com/shop_2.pdf\n"


def test_real_images_keep_only_checked_values(tmp_path):
    """One photo per handwritten invoice, and every field without annotation is left out."""
    (tmp_path / "enlazadas/BO1").mkdir(parents=True)
    (tmp_path / "enlazadas/BO1/etiquetas-annotations.csv").write_text(_LABELS)
    (tmp_path / "enlaces_imagenes.csv").write_text(_LINKS)
    (tmp_path / "inventario.csv").write_text(_INCLUDED)
    documents = {document["id"]: document for document in list_web_images(tmp_path)}
    handwritten = [document for key, document in documents.items() if key.startswith("web-BO1")]
    assert len(handwritten) == 1 and handwritten[0]["reference"]["totals"]["grand_total"] == "61.00"
    assert handwritten[0]["reference"]["header"]["number"] == "000007"
    assert "receiver.tax_id" in handwritten[0]["omitted_fields"] and "lines" in handwritten[0]["omitted_fields"]
    assert documents["web-PE1-c"]["country"] == "PE" and documents["web-EN1-d"]["country"] is None
    assert documents["web-J1"]["seller"] == documents["web-J2"]["seller"] == "shop"
    assert documents["web-J1"]["split"] == documents["web-J2"]["split"]
