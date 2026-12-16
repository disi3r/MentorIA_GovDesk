import pytest

from govdesk.procedures import Field, ValidationError, luhn_valid, validate


def cedula_with_check_digit(first_ten: str) -> str:
    return next(first_ten + str(d) for d in range(10) if luhn_valid(first_ten + str(d)))


def test_cedula_accepts_valid_and_normalises():
    cedula = cedula_with_check_digit("0010000000")
    formatted = validate(Field("c", "?", "cedula_do"), cedula)
    assert formatted == f"{cedula[:3]}-{cedula[3:10]}-{cedula[10]}"


@pytest.mark.parametrize("value", ["123", "00100000000000", "abc"])
def test_cedula_rejects_wrong_length(value):
    with pytest.raises(ValidationError):
        validate(Field("c", "?", "cedula_do"), value)


def test_cedula_rejects_wrong_check_digit():
    cedula = cedula_with_check_digit("0010000000")
    wrong = cedula[:10] + str((int(cedula[10]) + 1) % 10)
    with pytest.raises(ValidationError):
        validate(Field("c", "?", "cedula_do"), wrong)


def test_phone_and_email_and_contact():
    assert validate(Field("t", "?", "phone"), "(809) 555 0100") == "809-555-0100"
    assert validate(Field("t", "?", "phone"), "+1 809-555-0100") == "809-555-0100"
    assert validate(Field("e", "?", "email"), " Ana@Example.org ") == "ana@example.org"
    assert validate(Field("x", "?", "contact"), "ana@example.org") == "ana@example.org"
    for bad in ["555", "ana@", "nada"]:
        with pytest.raises(ValidationError):
            validate(Field("x", "?", "contact"), bad)


def test_choice_by_number_text_or_unique_fragment():
    spec = Field("tipo", "?", "choice", choices=("lámpara apagada", "bache", "otro"))
    assert validate(spec, "2") == "bache"
    assert validate(spec, "Lampara apagada") == "lámpara apagada"
    assert validate(spec, "hay un bache enorme") == "bache"
    with pytest.raises(ValidationError):
        validate(spec, "9")


def test_text_minimum_length():
    with pytest.raises(ValidationError):
        validate(Field("d", "?", "text", min_length=8), "aquí")
