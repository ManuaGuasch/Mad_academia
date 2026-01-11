import io
from app.models import Tutor, Alumno, DocumentoAlumno, DocumentoTipo


def test_reject_invalid_extension_upload(client, app):
    with app.app_context():
        from app.extensions import db
        # create tutor and alumno
        tutor = Tutor(nombre='Upload Tutor', ci='2222')
        db.session.add(tutor)
        db.session.flush()
        alumno = Alumno(nombre='Upload Kid', ci='3333', tutor_id=tutor.id)
        db.session.add(alumno)
        db.session.commit()
        # create documento row
        dt = DocumentoTipo.query.first()
        doc = DocumentoAlumno(alumno_id=alumno.id, documento_tipo_id=dt.id, estado='PENDIENTE')
        db.session.add(doc)
        db.session.commit()
        alumno_id = alumno.id
        doc_id = doc.id

    # try to upload .exe
    data = {
        'file': (io.BytesIO(b'data'), 'malware.exe')
    }
    res = client.post(f'/alumnos/{alumno_id}/documento/{doc_id}/upload', data=data, content_type='multipart/form-data', follow_redirects=True)
    assert b'Extensi' in res.data
