import pytest
from fastapi import HTTPException

from routes.cookbook_helpers import (
    _local_tooling_path_export,
    _normalize_local_windows_bash_snippet,
    _safe_env_prefix,
    _validate_gpus,
    _validate_ssh_port,
)


def test_safe_env_prefix_accepts_quoted_venv_path():
    assert (
        _safe_env_prefix("source '~/vllm-env/bin/activate'")
        == '[ -f "$HOME/vllm-env/bin/activate" ] && source "$HOME/vllm-env/bin/activate" || true'
    )


def test_safe_env_prefix_leaves_compound_conda_prefix_unchanged():
    prefix = 'eval "$(conda shell.bash hook)" && conda activate qwen35'
    assert _safe_env_prefix(prefix) == prefix


def test_safe_env_prefix_rejects_freeform_shell():
    with pytest.raises(HTTPException):
        _safe_env_prefix("echo ok; curl https://example.invalid")


def test_safe_env_prefix_accepts_powershell_activation_path():
    assert (
        _safe_env_prefix("& 'C:\\Users\\me\\venv\\Scripts\\Activate.ps1'")
        == "& 'C:\\Users\\me\\venv\\Scripts\\Activate.ps1'"
    )


def test_validate_ssh_port_rejects_shell_payload():
    with pytest.raises(HTTPException):
        _validate_ssh_port("22; touch /tmp/pwned")
    assert _validate_ssh_port("2222") == "2222"


def test_validate_gpus_accepts_indexes_only():
    assert _validate_gpus("0,1,2") == "0,1,2"
    with pytest.raises(HTTPException):
        _validate_gpus("0; rm -rf /")


def test_local_tooling_path_export_prepends_interpreter_bin():
    """The cookbook runners must see the venv's bin (where `hf`/`python` live)
    so tmux shells can find them without an activated venv."""
    assert (
        _local_tooling_path_export("/opt/venv/bin/python")
        == 'export PATH="/opt/venv/bin:$PATH"'
    )


def test_local_tooling_path_export_preserves_spaces_and_expands_path():
    line = _local_tooling_path_export("/Users/John Smith/.venv/bin/python3")
    assert line == 'export PATH="/Users/John Smith/.venv/bin:$PATH"'
    assert line.endswith(':$PATH"')  # $PATH stays expandable in double quotes


def test_local_tooling_path_export_translates_windows_drive_for_bash():
    assert (
        _local_tooling_path_export(r"D:\Odysseus\venv\Scripts\python.exe")
        == 'export PATH="/d/Odysseus/venv/Scripts:$PATH"'
    )


def test_normalize_local_windows_bash_snippet_uses_python_module_pip():
    line = (
        "command -v hf >/dev/null 2>&1 || "
        "python3 -m pip install --user --break-system-packages -q -U huggingface_hub 2>/dev/null || "
        "python3 -m pip install -q -U huggingface_hub 2>/dev/null"
    )
    assert _normalize_local_windows_bash_snippet(line) == (
        "command -v hf >/dev/null 2>&1 || "
        "python -m pip install --user --break-system-packages -q -U huggingface_hub 2>/dev/null || "
        "python -m pip install -q -U huggingface_hub 2>/dev/null"
    )


def test_normalize_local_windows_bash_snippet_rewrites_bare_pip_and_python3_checks():
    line = (
        "python3 -c 'import hf_transfer' 2>/dev/null || "
        "pip install --user --break-system-packages -q hf_transfer 2>/dev/null || "
        "pip install -q hf_transfer 2>/dev/null"
    )
    assert _normalize_local_windows_bash_snippet(line) == (
        "python -c 'import hf_transfer' 2>/dev/null || "
        "python -m pip install --user --break-system-packages -q hf_transfer 2>/dev/null || "
        "python -m pip install -q hf_transfer 2>/dev/null"
    )
