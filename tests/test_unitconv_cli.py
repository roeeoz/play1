import json
import subprocess
import sys

import pytest

from unitconv.cli import main
from unitconv.convert import convert


def run(capsys, *argv):
    code = main(list(argv))
    out, err = capsys.readouterr()
    return code, out, err


def test_text_output(capsys):
    code, out, err = run(capsys, "5", "km", "mi")
    assert code == 0
    assert out == "5 km = 3.10685596119 mi\n"
    assert err == ""


def test_text_output_negative_length(capsys):
    code, out, _ = run(capsys, "-3", "KM", "m")
    assert code == 0
    assert out == "-3 km = -3000 m\n"


def test_json_output(capsys):
    code, out, err = run(capsys, "2", "cup", "ml", "--json")
    assert code == 0
    assert err == ""
    data = json.loads(out)
    assert data == {
        "value": 2.0,
        "from": "cup",
        "to": "ml",
        "category": "volume",
        "result": pytest.approx(473.176473),
    }
    assert list(data) == ["value", "from", "to", "category", "result"]


def test_json_result_is_not_rounded(capsys):
    _, out, _ = run(capsys, "0.1", "m", "cm", "--json")
    assert json.loads(out)["result"] == convert(0.1, "m", "cm")[1]


@pytest.mark.parametrize(
    "argv", [["-40", "c", "f", "--json"], ["--json", "--", "-40", "c", "f"]]
)
def test_negative_temperature_with_and_without_double_dash(capsys, argv):
    code, out, _ = run(capsys, *argv)
    assert code == 0
    assert json.loads(out)["result"] == pytest.approx(-40)


def test_negative_scientific_value_after_double_dash(capsys):
    code, out, _ = run(capsys, "--", "-1e3", "m", "km")
    assert code == 0
    assert out == "-1000 m = -1 km\n"


@pytest.mark.parametrize(
    "argv, message",
    [
        (["1", "xyz", "m"], "unknown unit 'xyz'"),
        (["1", "km", "kg"], "cannot convert length 'km' to mass 'kg'"),
        (["abc", "m", "ft"], "invalid number 'abc'"),
        (["nan", "m", "ft"], "invalid number 'nan'"),
        (["-300", "c", "k"], "below absolute zero"),
        (["1", " ", "m"], "empty unit"),
        (["1", "km", "kg", "--json"], "cannot convert"),
    ],
)
def test_bad_input_exits_2(capsys, argv, message):
    code, out, err = run(capsys, *argv)
    assert code == 2
    assert out == ""
    assert err.startswith("python -m unitconv: error: ")
    assert message in err


@pytest.mark.parametrize("argv", [["1", "km"], [], ["1", "km", "m", "extra"], ["1", "km", "m", "--bogus"]])
def test_usage_errors_exit_2(capsys, argv):
    with pytest.raises(SystemExit) as info:
        main(argv)
    assert info.value.code == 2
    out, err = capsys.readouterr()
    assert out == ""
    assert "error:" in err


def test_help(capsys):
    with pytest.raises(SystemExit) as info:
        main(["--help"])
    assert info.value.code == 0
    out = capsys.readouterr().out
    for word in ("length", "mass", "volume", "temperature", "--json", "python -m unitconv"):
        assert word in out


def test_python_dash_m_entry_point():
    proc = subprocess.run(
        [sys.executable, "-m", "unitconv", "1", "km", "m"], capture_output=True, text=True
    )
    assert proc.returncode == 0
    assert proc.stdout == "1 km = 1000 m\n"


def test_python_dash_m_bad_unit_exits_2():
    proc = subprocess.run(
        [sys.executable, "-m", "unitconv", "1", "km", "xyz"], capture_output=True, text=True
    )
    assert proc.returncode == 2
    assert proc.stdout == ""
    assert "unknown unit 'xyz'" in proc.stderr
