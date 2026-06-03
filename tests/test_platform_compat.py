import core.platform_compat as platform_compat


def _reset_bash_cache(monkeypatch):
    monkeypatch.setattr(platform_compat, "_BASH_CACHE", None, raising=False)
    monkeypatch.setattr(platform_compat, "_BASH_PROBED", False, raising=False)


def test_find_bash_skips_wsl_launcher_and_uses_git_bash(monkeypatch):
    _reset_bash_cache(monkeypatch)
    monkeypatch.setattr(platform_compat, "IS_WINDOWS", True, raising=False)
    monkeypatch.setattr(platform_compat.shutil, "which", lambda name: r"C:\Windows\System32\bash.exe")
    monkeypatch.setattr(
        platform_compat.os.path,
        "exists",
        lambda p: p == r"C:\Program Files\Git\bin\bash.exe",
    )

    assert platform_compat.find_bash() == r"C:\Program Files\Git\bin\bash.exe"


def test_windows_to_bash_path_converts_drive_paths():
    assert (
        platform_compat.windows_to_bash_path(r"D:\Odysseus\venv\Scripts")
        == "/d/Odysseus/venv/Scripts"
    )


def test_windows_to_bash_path_leaves_posix_paths_alone():
    assert platform_compat.windows_to_bash_path("/opt/venv/bin") == "/opt/venv/bin"
