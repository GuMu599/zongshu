#!/usr/bin/env python3
"""Fetch a checksum-pinned CAJ converter and convert CAJ-family files to PDF."""

from __future__ import annotations

import hashlib
import io
import os
import platform
import subprocess
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

import requests


VERSION = "0.6.1"
RELEASE_API = "https://api.github.com/repos/rwv/caj2pdf-rust/releases/tags/v" + VERSION
PROJECT_ROOT = Path(__file__).resolve().parents[4]
TOOL_CACHE = PROJECT_ROOT / "tmp" / "tools" / ("caj2pdf-v" + VERSION)
PLATFORMS = {
    ("Windows", "amd64"): ("caj2pdf-v0.6.1-x86_64-pc-windows-msvc.zip",
                             "40996f34de7de287b9e9fadf0a181075a8161d411842bb27b2e3ff32a7ba4d87",
                             "caj2pdf.exe", "zip"),
    ("Windows", "x86_64"): ("caj2pdf-v0.6.1-x86_64-pc-windows-msvc.zip",
                              "40996f34de7de287b9e9fadf0a181075a8161d411842bb27b2e3ff32a7ba4d87",
                              "caj2pdf.exe", "zip"),
    ("Linux", "x86_64"): ("caj2pdf-v0.6.1-x86_64-unknown-linux-gnu.tar.gz",
                           "30bf3c74e123497d524de09a1eded3412d6f39407cb75685d686f59152ab8e5c",
                           "caj2pdf", "tar"),
    ("Linux", "aarch64"): ("caj2pdf-v0.6.1-aarch64-unknown-linux-gnu.tar.gz",
                            "2fa87a5235f1e5493195f94281dd7dfa5be9659d82d2e166b4a64d596c8356c6",
                            "caj2pdf", "tar"),
    ("Darwin", "x86_64"): ("caj2pdf-v0.6.1-x86_64-apple-darwin.tar.gz",
                             "24fb06fa7289aeb16d32a5a04cf0ed59df876d45129af5714b9522883ca1b0da",
                             "caj2pdf", "tar"),
    ("Darwin", "arm64"): ("caj2pdf-v0.6.1-aarch64-apple-darwin.tar.gz",
                            "5acc6930f5ddb55b2c4bdaadefd45065d7df662a1d4ac2e6ecb54962e944fb65",
                            "caj2pdf", "tar"),
}
MAX_ARCHIVE_BYTES = 20 * 1024 * 1024
MAX_BINARY_BYTES = 10 * 1024 * 1024


def platform_asset(system: str | None = None, machine: str | None = None) -> tuple[str, str, str, str]:
    system = system or platform.system()
    machine = machine or platform.machine()
    if machine == "AMD64":
        machine = "amd64" if system == "Windows" else "x86_64"
    if machine == "aarch64" and system == "Darwin":
        machine = "arm64"
    try:
        return PLATFORMS[(system, machine)]
    except KeyError:
        raise RuntimeError("当前系统或处理器架构没有可用的 CAJ 转换器预编译版本。") from None


def _asset_archive(asset: dict, expected_sha256: str, session) -> bytes:
    digest = str(asset.get("digest") or "")
    if digest != "sha256:" + expected_sha256:
        raise RuntimeError("CAJ 转换器发布文件校验信息与固定版本不一致。")
    response = session.get(asset["url"], headers={"Accept": "application/octet-stream"},
                           timeout=(15, 120))
    if not response.ok:
        raise RuntimeError("下载 CAJ 转换器失败（HTTP %d）。" % response.status_code)
    content = response.content
    if len(content) > MAX_ARCHIVE_BYTES:
        raise RuntimeError("CAJ 转换器压缩包超过允许大小。")
    if hashlib.sha256(content).hexdigest() != expected_sha256:
        raise RuntimeError("CAJ 转换器 SHA-256 校验失败。")
    return content


def _safe_member_name(value: str) -> str | None:
    path = PurePosixPath(value.replace("\\", "/"))
    if path.is_absolute() or ".." in path.parts:
        return None
    return path.name


def _extract_zip(content: bytes, executable_name: str, destination: Path) -> None:
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        names = {}
        for info in archive.infolist():
            name = _safe_member_name(info.filename)
            if name in (executable_name, "LICENSE", "THIRD-PARTY-NOTICES.txt"):
                if info.file_size > MAX_BINARY_BYTES:
                    raise RuntimeError("CAJ 转换器压缩包内文件超过允许大小。")
                names[name] = archive.read(info)
    _write_tool_files(names, executable_name, destination)


def _extract_tar(content: bytes, executable_name: str, destination: Path) -> None:
    with tarfile.open(fileobj=io.BytesIO(content), mode="r:gz") as archive:
        names = {}
        for member in archive.getmembers():
            name = _safe_member_name(member.name)
            if name in (executable_name, "LICENSE", "THIRD-PARTY-NOTICES.txt"):
                if not member.isfile() or member.size > MAX_BINARY_BYTES:
                    raise RuntimeError("CAJ 转换器压缩包内文件类型或大小不合法。")
                stream = archive.extractfile(member)
                if stream is not None:
                    names[name] = stream.read(MAX_BINARY_BYTES + 1)
    _write_tool_files(names, executable_name, destination)


def _write_tool_files(files: dict[str, bytes], executable_name: str, destination: Path) -> None:
    executable = files.get(executable_name)
    if not executable or len(executable) > MAX_BINARY_BYTES:
        raise RuntimeError("CAJ 转换器压缩包中缺少有效的命令行程序。")
    destination.mkdir(parents=True, exist_ok=True)
    executable_path = destination / executable_name
    temporary_path = executable_path.with_suffix(executable_path.suffix + ".part")
    temporary_path.write_bytes(executable)
    os.replace(temporary_path, executable_path)
    for name in ("LICENSE", "THIRD-PARTY-NOTICES.txt"):
        if name in files:
            (destination / name).write_bytes(files[name])
    if os.name != "nt":
        executable_path.chmod(0o755)


def ensure_converter(session=None) -> Path:
    asset_name, expected_sha256, executable_name, archive_type = platform_asset()
    executable = TOOL_CACHE / executable_name
    if executable.is_file():
        return executable
    session = session or requests.Session()
    response = session.get(RELEASE_API, timeout=(15, 45))
    if not response.ok:
        raise RuntimeError("读取 CAJ 转换器版本信息失败（HTTP %d）。" % response.status_code)
    release = response.json()
    asset = next((item for item in release.get("assets", []) if item.get("name") == asset_name), None)
    if asset is None:
        raise RuntimeError("固定版本的 CAJ 转换器没有提供当前平台安装包。")
    content = _asset_archive(asset, expected_sha256, session)
    if archive_type == "zip":
        _extract_zip(content, executable_name, TOOL_CACHE)
    else:
        _extract_tar(content, executable_name, TOOL_CACHE)
    return executable


def convert_to_pdf(source: Path, destination: Path, session=None) -> None:
    executable = ensure_converter(session)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.unlink(missing_ok=True)
    try:
        result = subprocess.run(
            [str(executable), str(source.resolve()), "-o", str(destination.resolve()), "--force"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
        )
    except subprocess.TimeoutExpired:
        destination.unlink(missing_ok=True)
        raise RuntimeError("CAJ 转 PDF 超时。") from None
    except OSError:
        destination.unlink(missing_ok=True)
        raise RuntimeError("CAJ 转换器无法启动。") from None
    if result.returncode != 0 or not destination.is_file():
        destination.unlink(missing_ok=True)
        detail = (result.stderr or result.stdout).strip()
        raise RuntimeError("CAJ 转 PDF 失败：" + (detail[:800] if detail else "转换器未生成 PDF 文件。"))
    with destination.open("rb") as converted:
        if b"%PDF-" not in converted.read(1024):
            destination.unlink(missing_ok=True)
            raise RuntimeError("CAJ 转换器输出不是有效的 PDF 文件。")
