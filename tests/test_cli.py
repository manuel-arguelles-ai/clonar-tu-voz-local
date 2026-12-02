from clonar_voz.cli import main


def test_clonar_exige_consentimiento(capsys):
    rc = main(["clonar", "--ref", "x.wav", "--ref-texto", "hola", "--texto", "hola"])
    assert rc == 2
    assert "consentimiento" in capsys.readouterr().err.lower()


def test_clonar_exige_texto(capsys):
    rc = main(["clonar", "--ref", "x.wav", "--ref-texto", "hola", "--consentimiento"])
    assert rc == 2


def test_clonar_exige_transcripcion(capsys):
    rc = main(["clonar", "--ref", "x.wav", "--texto", "hola", "--consentimiento"])
    assert rc == 2
    assert "transcripción" in capsys.readouterr().err


def test_doctor_corre(capsys):
    assert main(["doctor"]) in (0, 1)
    assert "Backend recomendado" in capsys.readouterr().out
