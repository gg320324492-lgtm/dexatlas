"""The MSI must refuse to install an older version over a newer one.

The defect
----------
On a machine with 1.2.1 installed, installing 1.2.0 with
``msiexec /i … /qn`` exited **0** with no error at all: ARP went back to
1.2.0, the ``.exe`` went back to 1.2.0, and the application's about page
said ``v1.2.0`` (``docs/reports/phase5-machine-verification.md`` §5.9.4,
measured 2026-11-28).  A user who double-clicked an old MSI got the old
version back, silently.

The cause is Tauri's ``bundle.windows.allowDowngrades``, which defaults to
**true** (``tauri-utils-2.10.4/src/config.rs``: ``#[serde(default =
"default_true")]``, and ``WindowsConfig::default`` sets ``true``).  The
project never set it, so the bundler rendered the ``{{#if
allow_downgrades}}`` branch of the WiX template --
``<MajorUpgrade … AllowDowngrades="yes" />`` -- and the MSI carried no
``DowngradeErrorMessage`` and no ``LaunchCondition`` to stop it.

The decision (project owner, 2026-11-30): refuse the downgrade.

What is checked
---------------
Three layers, because the switch only means something if it survives all
three:

1. **The configuration** -- ``tauri.conf.json`` sets
   ``bundle.windows.allowDowngrades`` to ``false``.  This is the layer a
   reader can change by hand, so it is asserted by name.
2. **The template** -- with the switch off, tauri-bundler renders the
   ``{{else}}`` branch, so the template has to carry the
   ``DowngradeErrorMessage`` / ``AllowSameVersionUpgrades`` form and the loc
   string it points at has to exist in tauri-bundler's
   ``default-locale-strings.xml``.  A template that lost that branch would
   render an empty ``MajorUpgrade`` and the MSI would have no downgrade rule
   at all.
3. **The generated WiX** -- ``desktop/src-tauri/target/release/wix/x64/main.wxs``
   is what ``candle`` actually compiled.  It is a build product and is not in
   the repository, so the assertion runs only where it exists and **fails**
   where it exists and says the wrong thing -- a build product that
   contradicts the configuration is the exact failure this file exists for.
   ``DEXATLAS_WIX_MAIN_WXS`` points the check at a generated file elsewhere
   (another worktree's target directory, a CI artifact).

None of the three needs Windows: the configuration is JSON, the template is
XML, and the generated file is XML.  The *measurement* that the refused
downgrade actually stops ``msiexec`` is a real-machine run recorded in the
report named above; this file pins the inputs that make it true.
"""

from __future__ import annotations

import json
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TAURI_DIR = ROOT / "desktop" / "src-tauri"
TAURI_CONF = TAURI_DIR / "tauri.conf.json"
WIX_TEMPLATE = TAURI_DIR / "wix" / "main.wxs"
#: Where ``tauri bundle`` leaves the WiX it renders from the template.  A
#: build product: absent in a fresh clone, present after a build.
GENERATED_WIX = TAURI_DIR / "target" / "release" / "wix" / "x64" / "main.wxs"

WIX_NS = "{http://schemas.microsoft.com/wix/2006/wi}"


def _windows_config() -> dict:
    conf = json.loads(TAURI_CONF.read_text(encoding="utf-8"))
    windows = conf.get("bundle", {}).get("windows")
    assert isinstance(windows, dict), "tauri.conf.json 里没有 bundle.windows 段"
    return windows


def _major_upgrade_elements(xml_text: str) -> list[ET.Element]:
    """Every ``MajorUpgrade`` element, whoever wrote the file.

    The generated WiX is a rendered template, so it parses as XML without the
    ``{{#if}}`` directives; the template itself does not, which is why the
    template is checked as text.
    """
    root = ET.fromstring(xml_text)
    return list(root.iter(f"{WIX_NS}MajorUpgrade"))


def test_the_configuration_refuses_a_downgrade() -> None:
    """``allowDowngrades`` has to be set, and set to ``false``.

    Tauri's default is ``true``, so an absent key is a downgrade allowed --
    which is what the machine run measured.  The key is asserted by its
    camelCase spelling because that is what the configuration file uses (the
    Rust field's serde alias is ``allow-downgrades``; both deserialize).
    """

    windows = _windows_config()
    assert "allowDowngrades" in windows, (
        "bundle.windows 里没有 allowDowngrades；Tauri 的默认值是 true，"
        "不写等于允许降级（docs/reports/phase5-machine-verification.md §5.9.4）"
    )
    assert windows["allowDowngrades"] is False, (
        f"allowDowngrades 是 {windows['allowDowngrades']!r}，必须是 false 才会拒绝降级"
    )


def test_the_template_carries_the_refusal_branch() -> None:
    """With the switch off, the template must render the refusing form.

    tauri-bundler renders ``{{#if allow_downgrades}}`` /
    ``{{else}}``; the ``else`` branch is the one that carries
    ``DowngradeErrorMessage`` and ``AllowSameVersionUpgrades``.  Losing it
    would leave the MSI with no downgrade rule and no message.
    """

    text = WIX_TEMPLATE.read_text(encoding="utf-8")
    assert "{{#if allow_downgrades}}" in text, "模板里没有 allow_downgrades 分支"
    assert "{{else}}" in text, "模板里没有 else 分支，关掉开关就渲染不出拒绝降级的那一半"

    else_branch = text.split("{{else}}", 1)[1].split("{{/if}}", 1)[0]
    upgrade = re.search(r"<MajorUpgrade\b[^>]*/>", else_branch)
    assert upgrade is not None, "else 分支里没有 MajorUpgrade"
    rendered = upgrade.group(0)
    assert 'DowngradeErrorMessage="!(loc.DowngradeErrorMessage)"' in rendered, (
        f"拒绝降级的那一行是 {rendered}；它必须带 DowngradeErrorMessage，"
        "否则旧包装不上时用户看不到任何原因"
    )
    assert 'AllowSameVersionUpgrades="yes"' in rendered, (
        f"拒绝降级的那一行是 {rendered}；同版本重装要留着（修复路径靠它）"
    )
    assert "AllowDowngrades" not in rendered, (
        f"拒绝降级的那一行是 {rendered}；AllowDowngrades 一出现就是允许降级"
    )


def test_the_refusal_message_is_supplied_by_the_bundler() -> None:
    """The loc string the refusal points at has to be one the bundler defines.

    ``!(loc.DowngradeErrorMessage)`` is resolved from ``locale.wxl``, which
    tauri-bundler writes from its own ``default-locale-strings.xml``.  A key
    it did not define would fail the ``candle`` run, not this test.

    Which bundler is in play is not recorded in ``Cargo.lock`` -- the npm
    package ships it as a prebuilt binary (``@tauri-apps/cli`` 2.12.6 in
    ``desktop/package-lock.json``, whose bundler baseline is 2.9.0) -- so the
    pinned crate's source is used when the machine has it, and the check
    degrades to the template's own text when it does not.  The degraded form
    is weaker and says so; it is not a silent pass of the same claim.
    """

    text = WIX_TEMPLATE.read_text(encoding="utf-8")
    match = re.search(r"DowngradeErrorMessage=\"!\((loc\.[A-Za-z0-9_]+)\)\"", text)
    assert match is not None, "模板的拒绝降级分支没有引用 loc 字符串"
    key = match.group(1)

    crate = _bundler_locale_strings()
    if crate is None:
        assert key == "loc.DowngradeErrorMessage", (
            f"模板引用了 {key}；本机没有 tauri-bundler 的源码可核对，"
            "而打包器自带的键只有 DowngradeErrorMessage 这一个"
        )
        pytest.skip("本机没有解包 tauri-bundler 的源码，只核对了模板引用的键名")

    assert f'Id="{key.removeprefix("loc.")}"' in crate.read_text(encoding="utf-8"), (
        f"{crate} 里没有 {key.removeprefix('loc.')}，模板引用的 loc 键会解析不出来"
    )


#: Where ``cargo`` unpacks the crates it builds.  Read, never written.
CARGO_SRC = Path.home() / ".cargo" / "registry" / "src"


def _bundler_locale_strings() -> Path | None:
    """tauri-bundler's own locale strings, if this machine has unpacked it.

    The bundler is not a dependency of the desktop crate -- it ships inside
    the npm package as a prebuilt binary -- so this is a best-effort lookup
    of whatever version ``cargo`` happens to have unpacked, not a pin.  The
    caller treats a miss as a weaker check, not as a pass.
    """

    if not CARGO_SRC.is_dir():
        return None
    for registry in sorted(CARGO_SRC.iterdir()):
        for crate in sorted(registry.glob("tauri-bundler-*/src/bundle/windows/msi")):
            strings = crate / "default-locale-strings.xml"
            if strings.is_file():
                return strings
    return None


def _generated_wix() -> Path | None:
    override = os.environ.get("DEXATLAS_WIX_MAIN_WXS")
    if override:
        path = Path(override)
        return path if path.is_file() else None
    return GENERATED_WIX if GENERATED_WIX.is_file() else None


def test_the_generated_wix_refuses_a_downgrade() -> None:
    """The build product has to say ``no`` where the configuration says ``false``.

    This is the layer that catches a template the bundler did not re-render, a
    stale ``target/`` from before the switch was turned off, and a template
    edit that renders the wrong branch.  It is skipped where no build product
    exists -- a fresh clone has none -- and it never passes by being absent
    where one does exist but says the wrong thing.
    """

    path = _generated_wix()
    if path is None:
        pytest.skip(
            "没有生成过的 WiX（desktop/src-tauri/target/release/wix/x64/main.wxs）；"
            "先跑 npm run tauri build，或用 DEXATLAS_WIX_MAIN_WXS 指向生成物"
        )

    upgrades = _major_upgrade_elements(path.read_text(encoding="utf-8"))
    assert upgrades, f"{path} 里没有 MajorUpgrade，这份 WiX 不是这个模板渲染出来的"
    for upgrade in upgrades:
        assert upgrade.get("AllowDowngrades") is None, (
            f"{path} 的 MajorUpgrade 是 {upgrade.attrib}；"
            "AllowDowngrades 出现即允许降级，配置里的 false 没有生效"
            "（模板没重新渲染？target/ 是旧的？）"
        )
        assert upgrade.get("DowngradeErrorMessage"), (
            f"{path} 的 MajorUpgrade 是 {upgrade.attrib}；拒绝降级的那一半没有被渲染出来"
        )
