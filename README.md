# SHARC-Orbit

SHARC-Orbit is an open-source implementation of the epfd↓ (downlink) methodology of Recommendation ITU-R S.1503-4, developed under the coordination of National Telecommunications Agency (ANATEL), the regulatory body of telecommunication sector in Brazil.

SHARC-Orbit can be used for studies related to single-entry epfd↓ of non-GSO systems in comparison with limits defined by the Article 22 of the Radio Regulations of ITU. The epfd↑ (uplink) and inter-satellite (epfd_is) parts of the Recommendation ITU-R S.1503-4 are not implemented. SHARC-Orbit also includes potential methods for computation of the aggregate epfd↓ limits of Resolution 76 currently under study.

The repository is open to the ITU-R membership and interested entities to use, review and contribute to its further development. Its purpose is to make epfd studies transparent, reproducible and comparable, and to support the assessment of proposals to modify Recommendation ITU-R S.1503, related Recommendations and the Resolution 76 methodologies. Different branches can have variations focused on specific studies including those performed at ITU-R WP4A.

SHARC-Orbit is not the reference validation software of the Radiocommunication Bureau, and its results are not official examination findings. Options that depart from the Recommendation are marked as non-normative in every result.

Contact: bsat@anatel.gov.br

## About this version

This is an **academic version**, written in Python to facilitate collaboration
between ITU Members. It is **not a commercial solution** and is not
intended to be one.

The software is **still under active development**: features, methods, and
numerical results may change, and some parts are still being validated.
**Suggestions for improvement are very welcome.**

## Two kinds of calculation

SHARC-Orbit does two different things, and it matters which one you are using.

**Single-entry following the Recommendation ITU-R S.1503-4.** The version of
SHARC-Orbit in the main branch allows checking the compliance of a non-GSO system
against the single-entry epfd↓ limits of Article 22. The calculation is the
one defined in Recommendation ITU-R S.1503-4: it searches for the worst-case
geometry, simulates the epfd↓ over time, builds the CCDF and gives a Pass or
Fail for each limit point (Table 17), with a summary report laid out as in
§D7.3. In addition, different branches of this repository are used for specific
studies on potential modifications to the ITU-R S.1503-4 components.

**Aggregate is a set of studies related to Res. 76.** It combines several non-GSO systems and
compares them with the aggregate epfd↓ limits of Resolution 76. No ITU-R
Recommendation defines this calculation yet. SHARC-Orbit offers four candidate
methods that are being discussed in ITU-R WP 4A. Their results show the
Resolution 76 curves for reference but give no Pass or Fail, and the methods
may change from one version to the next.

| You want to… | Use | Kind |
|---|---|---|
| Check one system against Article 22 | **Single-entry** page, geometry source *WCGA* | Recommendation |
| Reproduce a published run at a known geometry | **Single-entry**, geometry source *Defined geometry* | Option outside the Recommendation |
| Look for the worst case only inside some countries | **Single-entry**, *territorial WCGA* | Option outside the Recommendation |
| See how one system behaves over a grid of earth stations | **Single-entry**, geometry source *ES×GSO grid* | Study |
| Combine several systems | **Aggregate** (one method) or **Launcher** (several methods at once) | Study |

Options outside the Recommendation are off by default. Every run saves its
settings, and most of these options are also stated in the results and in the
report of the run.

The code is organised around the same split. Developers can find which module
belongs to which side in
[`ARCHITECTURE.md`, section 2](ARCHITECTURE.md#2-normative-scope-single-entry-vs-aggregate-studies).

---

## How to use this README

If you only want to run simulations:

1. [Install SHARC-Orbit](#first-installation) on a computer that does not have
   it yet, or [update it](#updating) if it is already installed.
2. [Start the app and run a simulation](#executing).
3. If something goes wrong, see [Troubleshooting](#troubleshooting).

[What SHARC-Orbit covers](#what-it-covers) lists the features of each kind of
calculation. The sections after Troubleshooting (layout, isolation rules,
distributed processing, roadmap) are reference material for developers and for
whoever runs a computing cluster. Long platform walkthroughs are folded: click a
heading to expand it.

**Native Windows is the standard local path** and is documented in this file
([install](#windows) · [run](#executing) · [update](#updating) ·
[update from ZIP](#updating-from-zip)). On a restricted network, enable the
domains in [Restricted network](#firewall-allowlist) before installing.

---

<a id="first-installation"></a>

## 1. First Installation of SHARC-Orbit

If this computer **already has** a clone with a working `.venv`, do **not** install again. Go to [§ 2. Updating](#updating).

<details>
<summary><strong>Linux / macOS</strong></summary>

The project standardises on [`uv`](https://docs.astral.sh/uv/) for the Python
interpreter and the venv — same tool on every platform, and it pins the exact
patch (**3.12.3**) the Ray cluster requires.

```bash
# from repository root

# install uv once (skip if already present):
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.local/bin/env                 # add uv to PATH (or restart the shell)

uv python install 3.12.3                # fetch the pinned interpreter (one-time)
uv venv --python 3.12.3 .venv           # create the venv on that exact patch
source .venv/bin/activate
uv pip install -r requirements.txt      # .mdb parsing is pure-Python (access-parser); no OS binary needed

export PYTHONPATH="$(pwd)"              # the engine in src/ must be importable
streamlit run streamlit_app/app.py
```

Browser opens at `http://localhost:8501`. No authentication; single-user local.

> Reading `.mdb` filings needs nothing extra. Only **Manual system → Register
> as filing** (writes real JET4 `.mdb` pairs) needs a full JDK; without one it
> falls back to YAML + mask-XML and everything else works unchanged.

</details>

<a id="windows"></a>

<details>
<summary><strong>Windows</strong> — native Windows is the standard local path (full walkthrough)</summary>

Windows PowerShell · Python 3.12.3 · uv · Streamlit · local standalone mode.
No Conda, Docker, WSL2, Microsoft Store Python, or python.org installer needed.

> Commands copied from a PDF may wrap across lines — the wraps are visual only.
> Prefer copying from this Markdown file.

One-time procedure, in PowerShell (no Administrator needed). If this machine
already has a working clone, go to [§ 2. Updating](#updating) instead.

If the machine can only reach an allowlist, **enable the domains in
[Restricted network](#firewall-allowlist) first** (HTTPS/443 to `github.com`,
`api.github.com`, `release-assets.githubusercontent.com`, `pypi.org`,
`files.pythonhosted.org`, `cdn.winget.microsoft.com`, `winget.azureedge.net`,
`storeedgefd.dsx.mp.microsoft.com`).

**a. Install the tools** — Git, GitHub CLI and uv. `winget` writes the new
`PATH` to the registry but cannot change a shell that is already running, so
the last two lines re-read it and check the tools answer. Run the whole block:

```powershell
winget install --id Git.Git -e --source winget --accept-package-agreements --accept-source-agreements
winget install --id GitHub.cli -e --source winget --accept-package-agreements --accept-source-agreements
winget install --id astral-sh.uv -e --source winget --accept-package-agreements --accept-source-agreements

$env:PATH = [System.Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH","User")
git --version; gh --version; uv --version
```

**Three version numbers must print.** Ignore winget's *"restart your shell"*
notice — the line above does that job without a restart. Skipping it is the
most common way this install fails: the next step then stops with
*"gh is not recognized"*.

**No `winget` on this machine?** That is the normal state of a fresh **Windows
Server** image. Get a portable one first — see the block below — then come back
to the three lines above.

<a id="winget-bootstrap"></a>

<details>
<summary><strong>Windows Server, or a machine with no <code>winget</code></strong> — get a portable WinGet, then run § 1a</summary>

Step **1a** above needs `winget`. On a desktop Windows it is already there. On
**Windows Server** — and on Windows Sandbox and some stripped images — it is
not: those ship without the App Installer package that provides it.

**Shortcut worth one command first** — *not* part of the procedure below. When
App Installer is present but simply not registered for this account, this is
enough:

```powershell
Add-AppxPackage -RegisterByFamilyName -MainPackage Microsoft.DesktopAppInstaller_8wekyb3d8bbwe
winget --version
```

If it errors, the package is genuinely absent — which is the Windows Server 2022
case — and everything from here on is the procedure that was **tested end to end
on that server**, reproduced as it was run.

Tested end to end on **Windows Server 2022 Standard** (build 20348, x64) with
**WinGet v1.29.290**. No Administrator rights are needed: the package is
unpacked under `%LOCALAPPDATA%\WinGetPortable` and put on the `PATH` of the
current shell only.

On a restricted network this needs `github.com` and
`release-assets.githubusercontent.com` for the download, plus the `winget`
catalog hosts — see [Restricted network](#firewall-allowlist).

> **Disclaimer.** The Restricted-network table is the documented allowlist for
> **Windows 10 and Windows 11**, where App Installer already ships `winget`.
> On **any other Windows version** (Windows Server, LTSC, Sandbox, and similar
> images) you may also need to allow `aka.ms` and `download.microsoft.com`
> (HTTPS/443) to install WinGet itself — that is the official
> `https://aka.ms/getwinget` redirect and the Microsoft-hosted payload.

**1. Confirm the platform.**

```powershell
Get-ComputerInfo |
    Select-Object WindowsProductName, WindowsVersion, OsBuildNumber, OsArchitecture
[Environment]::Is64BitOperatingSystem
```

On the tested server: `Windows Server 2022 Standard`, build `20348`, `64-bit`,
and `True`. The rest of this block assumes **x64**.

**2. Download the official package.**

```powershell
$wingetBundle = "$env:TEMP\Microsoft.DesktopAppInstaller_8wekyb3d8bbwe.msixbundle"

Invoke-WebRequest `
    -Uri "https://github.com/microsoft/winget-cli/releases/latest/download/Microsoft.DesktopAppInstaller_8wekyb3d8bbwe.msixbundle" `
    -OutFile $wingetBundle

Test-Path $wingetBundle
```

`True` means the download landed.

**3. Unpack the bundle.** A `.msixbundle` is a ZIP: copy it under a `.zip` name
and expand it, because `Expand-Archive` goes by extension.

```powershell
$wingetRoot = "$env:LOCALAPPDATA\WinGetPortable"
New-Item -ItemType Directory -Force -Path $wingetRoot | Out-Null

$bundleZip = "$wingetRoot\Microsoft.DesktopAppInstaller.zip"
Copy-Item $wingetBundle $bundleZip -Force

$bundleDir = "$wingetRoot\Bundle"
Expand-Archive -LiteralPath $bundleZip -DestinationPath $bundleDir -Force

Get-ChildItem $bundleDir -File | Select-Object Name, Length
```

On x64 the listing must contain **`AppInstaller_x64.msix`**.

**4. Unpack the x64 payload**, the same way:

```powershell
$x64Msix = Join-Path $bundleDir "AppInstaller_x64.msix"
Test-Path $x64Msix

$x64Zip = "$wingetRoot\AppInstaller_x64.zip"
Copy-Item $x64Msix $x64Zip -Force

$wingetExtracted = "$wingetRoot\x64"
New-Item -ItemType Directory -Force -Path $wingetExtracted | Out-Null
Expand-Archive -LiteralPath $x64Zip -DestinationPath $wingetExtracted -Force

Get-ChildItem $wingetExtracted -Recurse -File |
    Where-Object { $_.Name -match "winget|AppInstallerCLI" } |
    Select-Object Name, FullName, Length
Get-ChildItem $wingetExtracted -Recurse -File |
    Where-Object { $_.Name -eq "resources.pri" } |
    Select-Object Name, FullName, Length
```

`winget.exe` and `resources.pri` must both be there — `winget.exe` alone starts
and then fails to render its own output.

**5. Test it before trusting it.**

```powershell
Push-Location $wingetExtracted
Get-Location

.\winget.exe --version
.\winget.exe --info
.\winget.exe source list
.\winget.exe search --id Git.Git -e --source winget --accept-source-agreements
```

`source list` must include `winget  https://cdn.winget.microsoft.com/cache`, and
the search must return a result — that is what proves the CDN is reachable
through the network policy, before anything is installed.

**6. Put it on the `PATH` of this shell.**

```powershell
$env:PATH = "$env:LOCALAPPDATA\WinGetPortable\x64;" + $env:PATH
Get-Command winget
winget --version
```

**7. Go to the folder that will hold the clone.** The path below is the one the
rest of this README uses; the tested run used its own (`…\Documents\Python\Projetos`
under the server's admin account). Any folder works:

```powershell
Set-Location "$HOME\Documents\Python\Projetos"
Get-Location
```

**8. Run § 1a with it** — this is step **1a**, one tool at a time. The three
installs are the same; the difference is that each `PATH` refresh is followed by
re-adding the portable WinGet, and the tools are checked as they land so a
failure surfaces on the spot rather than three installs later.

```powershell
winget install --id Git.Git -e --source winget --accept-package-agreements --accept-source-agreements

$env:PATH = [System.Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH","User")
$env:PATH = "$env:LOCALAPPDATA\WinGetPortable\x64;" + $env:PATH
git --version; winget --version
```

```powershell
winget install --id GitHub.cli -e --source winget --accept-package-agreements --accept-source-agreements

$env:PATH = [System.Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH","User")
$env:PATH = "$env:LOCALAPPDATA\WinGetPortable\x64;" + $env:PATH
gh --version; git --version; winget --version
```

```powershell
winget install --id astral-sh.uv -e --source winget --accept-package-agreements --accept-source-agreements

$env:PATH = [System.Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH","User")
$env:PATH = "$env:LOCALAPPDATA\WinGetPortable\x64;" + $env:PATH
git --version; gh --version; uv --version; winget --version
```

> **The second `PATH` line is not redundant, and it is why this step is not the
> single block of § 1a.** The first line *replaces* the session `PATH` with the
> registry's Machine + User values, and the portable WinGet is in neither — so
> without re-adding it, `winget` disappears from the shell immediately after the
> install that needed it. Re-add it after every refresh for the rest of the
> session.

The tested server printed:

```
git version 2.55.0.windows.3
gh version 2.101.0
uv 0.12.15
winget v1.29.290
```

Four version numbers: continue from [§ 1b](#windows) — step **1a** is now done.
The portable WinGet is on the `PATH` of this window only; a new window needs
step 6 again, or the folder added to the user `PATH` permanently.

</details>

**b. Sign in to GitHub and clone.** The browser opens — sign in with an account
that has access to `SIMULATOR-WG/SHARC-Orbit` and authorize GitHub CLI:

```powershell
gh auth login --hostname github.com --git-protocol https --web

New-Item -ItemType Directory -Force -Path "$HOME\Documents\Python\Projetos" | Out-Null
Set-Location "$HOME\Documents\Python\Projetos"
gh repo clone SIMULATOR-WG/SHARC-Orbit sharc-orbit
Set-Location .\sharc-orbit
```

**c. Python 3.12.3, venv, dependencies.** uv provides the interpreter — do not
install Python from the Microsoft Store or python.org. The exact patch
**3.12.3** is required (`3.12` alone can pick a newer patch):

```powershell
uv python install 3.12.3
uv venv --python 3.12.3 .venv
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
```

Verify:

```powershell
& .\.venv\Scripts\python.exe --version
& .\.venv\Scripts\python.exe -c "import streamlit, plotly, numpy, pandas, scipy, numba, matplotlib, ray, access_parser; print('dependencies OK')"
```

Expect `Python 3.12.3` and `dependencies OK`.

**d. Run:**

```powershell
$env:PYTHONPATH = (Get-Location).Path
& .\.venv\Scripts\python.exe -m streamlit run .\streamlit_app\app.py
```

The browser opens at `http://localhost:8501`. Stop with `Ctrl+C`. Done.
Later launches: [§ 3](#executing). Updates: [§ 2](#updating).

Two rules behind the commands above:

- Never activate `.venv`. Calling `.venv\Scripts\python.exe` directly sidesteps
  PowerShell `ExecutionPolicy` entirely.
- `PYTHONPATH` must be the repository root (the engine lives in `src/`) and is
  per-window — set it in every new terminal, or use the [start script](#optional-start-script) below.

Once installed, SHARC-Orbit makes **no outbound network connection**. Internet
is needed only to install and to update.

Use **WSL2 or Linux** instead only for multi-node Ray or parity with the
production Linux path. (On native Windows, workers start with `spawn` — a
slightly slower cold start, same results.)

<details>
<summary>Joining a Ray cluster from Windows</summary>

Standalone (default) needs none of this. To join a Windows node to a Ray head
elsewhere, Ray enforces two things — an opt-in env var, and a Python patch that
matches the head exactly (3.12.3, which the install above already gives you):

```powershell
$env:RAY_ENABLE_WINDOWS_OR_OSX_CLUSTER = "1"   # Ray refuses Windows multi-node without it
ray start --address=<HEAD_IP>:6379
```

Ray marks Windows clustering experimental; prefer WSL2 or Linux for multi-node
work.

</details>

<details>
<summary>WSL2 (alternative)</summary>

Full parity with the Linux server. In an elevated PowerShell:
`wsl --install -d Ubuntu-22.04` (reboot if prompted), then inside Ubuntu:

```bash
sudo apt update && sudo apt install -y git
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.local/bin/env

mkdir -p ~/projects && cd ~/projects   # keep the clone in the WSL fs — /mnt/c is 10-50x slower
git clone https://github.com/SIMULATOR-WG/SHARC-Orbit.git sharc-orbit
cd sharc-orbit
uv python install 3.12.3
uv venv --python 3.12.3 .venv
uv pip install --python .venv/bin/python -r requirements.txt

export PYTHONPATH="$(pwd)"
.venv/bin/python -m streamlit run streamlit_app/app.py
```

Open `http://localhost:8501` in a Windows browser — WSL2 forwards the port.
Numba fork-safety is handled in code (`src/__init__.py` pins
`NUMBA_THREADING_LAYER=workqueue`); no manual step.

**Multi-node Ray from WSL2** needs mirrored networking (Windows 11 22H2+) —
otherwise the head cannot route back to WSL2's NAT IP. On the Windows host
(`Set-Content` replaces `.wslconfig`; re-add any limits you had there):

```powershell
@"
[wsl2]
networkingMode=mirrored
"@ | Set-Content -Encoding ASCII $env:USERPROFILE\.wslconfig
Set-NetFirewallHyperVVMSetting -Name '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' -DefaultInboundAction Allow  # elevated
wsl --shutdown
```

Then inside WSL2: `ray start --address=<head_ip>:6379` (Python 3.12.3 on every
node).

</details>

<details>
<summary>Writing real <code>.mdb</code> filings (JDK)</summary>

Only the **Manual system → Register as filing** button writes real JET4 `.mdb`
pairs, via the Java helper in `tools\jackcess\`. It needs a full JDK
(`jdk.compiler` module — a JRE is not enough):

```powershell
winget install --id Microsoft.OpenJDK.21 -e --source winget --accept-package-agreements --accept-source-agreements

$env:PATH = [System.Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH","User")
java --version
```

The `PATH` line is the same one from § 1a — a fresh winget install is not
visible to a shell that is already running. Restart Streamlit afterwards so it
inherits the new `PATH`. On the [portable WinGet](#winget-bootstrap) route,
re-add its folder to `PATH` after that line, as § 1a's note explains.

Without a JDK the button falls back to a YAML + mask-XML filing; everything
else works unchanged. Nothing else needs Java.

</details>

<details>
<summary>Windows vs Linux notes</summary>

- Workers start with `spawn` (not `fork`): slightly slower cold start, same
  results.
- `src\launcher_ui.py` and the `--kill-port` helper are Unix-only leftovers —
  the app uses neither.
- Dependencies come from the root `requirements.txt` only. There is no root
  `pyproject.toml`; do not run `uv sync` (the `streamlit_app/pyproject.toml`
  stub omits `ray` and `access-parser`).

</details>

</details>

<a id="firewall-allowlist"></a>

<details>
<summary><strong>Restricted network</strong> — enable these domains: github.com, api.github.com, release-assets.githubusercontent.com, pypi.org, files.pythonhosted.org, cdn.winget.microsoft.com, winget.azureedge.net, storeedgefd.dsx.mp.microsoft.com (+ astral.sh on Linux/macOS/WSL2)</summary>

SHARC-Orbit needs the network to install and update. Everything else stays
on localhost: map data, the Plotly bundle and the favicon are served locally,
and Streamlit's telemetry and e-mail prompt are disabled.

**Enable outbound HTTPS (port 443) to these domains before installing or
updating:**

| Domain | Must be enabled for |
|---|---|
| `github.com` | clone (`git` / `gh`), ZIP download, uv Python builds when pointed at GitHub; Git / GitHub CLI / uv installer payloads via `winget`; the WinGet release itself on the [portable route](#winget-bootstrap) |
| `api.github.com` | GitHub CLI (`gh auth`, `gh repo clone`) |
| `release-assets.githubusercontent.com` | GitHub release / source-asset downloads (uv's CPython builds on the GitHub mirror, and the `.msixbundle` on the portable-WinGet route) |
| `pypi.org` | package index (`uv pip install -r requirements.txt`) |
| `files.pythonhosted.org` | wheel and sdist files from PyPI |
| `cdn.winget.microsoft.com` | `winget` community catalog (`https://cdn.winget.microsoft.com/cache`) |
| `winget.azureedge.net` | older `winget` catalog URL, still used on some Windows builds |
| `storeedgefd.dsx.mp.microsoft.com` | `winget` Microsoft Store source (queried even with `--source winget`) |
| `astral.sh` | official `uv` installer — **Linux / macOS / WSL2 only**; on Windows `uv` comes from `winget` |

> **Disclaimer — installing WinGet on Windows other than 10 / 11.** The table
> above is the documented allowlist for **Windows 10 and Windows 11**, where
> App Installer already provides `winget`. On **any other Windows version**
> (Windows Server, LTSC, Sandbox, and similar images) it may also be necessary
> to allow `aka.ms` and `download.microsoft.com` (outbound HTTPS/443) to
> *install* WinGet itself — the official `https://aka.ms/getwinget` redirect
> and the Microsoft-hosted installer. Enable those in addition to the table,
> then follow [portable WinGet](#winget-bootstrap).

If `winget` still cannot install Git, GitHub CLI and `uv`, ask the
administrator to install the three tools, then continue from [§ 1b](#windows).

`uv python install` tries Astral's CDN before GitHub and can stall if that
host is dropped silently. Point it straight at GitHub first:

```powershell
$env:UV_PYTHON_INSTALL_MIRROR = "https://github.com/astral-sh/python-build-standalone/releases/download"
```

<a id="offline-install"></a>

**Offline / air-gapped machine.** Prepare both pieces on a connected Windows
machine with the same Python 3.12.3:

```powershell
# 1. dependency wheelhouse (pip wheel builds the one sdist-only package, access-parser):
uv pip install --python .\.venv\Scripts\python.exe pip
& .\.venv\Scripts\python.exe -m pip wheel -r requirements.txt -w .\wheels

# 2. interpreter: uv python dir prints where the managed CPython lives
uv python dir
```

Copy `wheels\` next to the clone and the `cpython-3.12.3-*` folder to the same
`uv python dir` location on the offline machine, then:

```powershell
uv venv --python 3.12.3 .venv
uv pip install --python .\.venv\Scripts\python.exe --offline --no-index --find-links .\wheels -r requirements.txt
```

</details>

---

<a id="updating"></a>

## 2. Updating SHARC-Orbit version

For a machine that already has a working install ([§ 1](#first-installation)
otherwise). An update replaces only tracked source; uploads, run history and
the app database under `streamlit_app/data/` survive, as do untracked files you
added. **Stop Streamlit (`Ctrl+C`) before updating**, and never clone a second
copy or use `git reset --hard`.

<details>
<summary><strong>Windows (PowerShell)</strong> — git pull</summary>

Use this path when the install is a git clone (`gh repo clone` / `git clone`).
If the copy came from a GitHub ZIP, use [update from a GitHub ZIP](#updating-from-zip) instead.

```powershell
Set-Location "$HOME\Documents\Python\Projetos\sharc-orbit"
git status
git pull --ff-only origin main
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
```

Then run as in [§ 3](#executing). `git status` may list untracked files — those
never block the pull (for example `run_sharc_orbit.ps1` or `data\exports\`).
If `git pull --ff-only` fails, do **not** retry with a plain `git pull`:

| Failure | What to do |
|---|---|
| authentication / `repository not found` | `gh auth status`, then `gh auth login --hostname github.com --git-protocol https --web` (complete org SSO if asked) |
| `Your local changes … would be overwritten` | tracked files were edited — copy them aside or commit on another branch, pull again |
| `Not possible to fast-forward` | local `main` has extra commits: `git switch -c backup-local-main` and ask the maintainer |

If `.venv\Scripts\python.exe --version` is no longer `3.12.3`: stop
Streamlit (Windows locks a running `.venv`), `Remove-Item -Recurse -Force
.\.venv`, and redo [§ 1c](#windows). No PyPI access? Use the
[offline install](#offline-install).

Do **not** clone a second copy, do **not** use `git reset --hard`, and if
`git pull --ff-only` fails do **not** retry with a plain `git pull`.

</details>

<a id="updating-from-zip"></a>

<details>
<summary><strong>Windows</strong> — update from a GitHub ZIP</summary>

Use this when git / `gh` is not available. Prefer [git pull](#updating) when
the folder is a clone.

**1. Get the ZIP from GitHub.** Open
[`SIMULATOR-WG/SHARC-Orbit`](https://github.com/SIMULATOR-WG/SHARC-Orbit)
(sign in if the repository is private) → **Code** → **Download ZIP**.
That saves `SHARC-Orbit-main.zip`. Direct URL for `main`:

`https://github.com/SIMULATOR-WG/SHARC-Orbit/archive/refs/heads/main.zip`

**2. Stop Streamlit** (`Ctrl+C`).

**3. Overwrite the existing folder from File Explorer.** The ZIP does not
contain `.venv` or `streamlit_app\data`, so uploads, runs and the interpreter
stay in place:

1. Right-click `SHARC-Orbit-main.zip` → **Extract All…** (or open the ZIP).
2. Open the inner folder (`SHARC-Orbit-main`). Select all (`Ctrl+A`) and copy.
3. Paste into `Documents\Python\Projetos\sharc-orbit`. When Windows asks,
   choose **Replace the files in the destination**. Copy the *contents* of
   `SHARC-Orbit-main`, not the folder itself — otherwise you get a nested
   `sharc-orbit\SHARC-Orbit-main\`.
4. Reinstall packages:

```powershell
Set-Location "$HOME\Documents\Python\Projetos\sharc-orbit"
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
```

Then run as in [§ 3](#executing). If `.venv\Scripts\python.exe --version` is no
longer `3.12.3`, stop Streamlit, `Remove-Item -Recurse -Force .\.venv`, and redo
[§ 1c](#windows). No PyPI access? Use the [offline install](#offline-install).

<details>
<summary>Same overwrite from PowerShell</summary>

```powershell
$install = "$HOME\Documents\Python\Projetos\sharc-orbit"
$zip = "$HOME\Downloads\SHARC-Orbit-main.zip"   # rename if the download is tagged
$staging = Join-Path $env:TEMP "SHARC-Orbit-zip-update"

if (Test-Path $staging) { Remove-Item -Recurse -Force $staging }
Expand-Archive -Path $zip -DestinationPath $staging -Force
$src = (Get-ChildItem $staging -Directory | Select-Object -First 1).FullName
Copy-Item -Path "$src\*" -Destination $install -Recurse -Force
Remove-Item -Recurse -Force $staging

Set-Location $install
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
```

</details>

</details>

<details>
<summary><strong>Linux / macOS / WSL2</strong></summary>

```bash
# stop Streamlit first (Ctrl+C); from the repository root:
git status
git pull --ff-only origin main
uv pip install --python .venv/bin/python -r requirements.txt
```

Then [§ 3](#executing).

</details>

---

<a id="executing"></a>

## 3. Executing SHARC-Orbit simulations

Every launch needs two things: the **repository root** on `PYTHONPATH` (so
`import src` works) and the **venv** interpreter (so Streamlit is the one
installed in `.venv`).

Do not use a global `streamlit` or `python` from the Microsoft Store / PATH.

MDB filings go through the **Upload** page. Copying files into
`streamlit_app/data/uploads/` by hand is not equivalent — the app also inspects
the filing and registers it in its database.

<details>
<summary><strong>Windows (PowerShell)</strong></summary>

```powershell
Set-Location "$HOME\Documents\Python\Projetos\sharc-orbit"
$env:PYTHONPATH = (Get-Location).Path
& .\.venv\Scripts\python.exe -c "import src; print('src importable OK')"
& .\.venv\Scripts\python.exe -m streamlit run .\streamlit_app\app.py
```

`$env:PYTHONPATH = (Get-Location).Path` applies only to this PowerShell window.
You must set it again after opening a new terminal.

Browser: `http://localhost:8501`. If it does not open, paste that URL yourself.
Stop with `Ctrl+C` in the same window.

If port **8501** is already in use:

```powershell
& .\.venv\Scripts\python.exe -m streamlit run .\streamlit_app\app.py --server.port 8502
```

then open `http://localhost:8502`.

Activating `.venv` (`Activate.ps1`) is never needed — calling
`.venv\Scripts\python.exe` directly sidesteps `ExecutionPolicy`.

<a id="optional-start-script"></a>

**Optional start script.** Create `run_sharc_orbit.ps1` once, in the repository
root:

```powershell
@'
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:PYTHONPATH = $PSScriptRoot
& "$PSScriptRoot\.venv\Scripts\python.exe" -m streamlit run "$PSScriptRoot\streamlit_app\app.py"
'@ | Set-Content -Encoding UTF8 .\run_sharc_orbit.ps1
```

Run it with:

```powershell
powershell.exe -ExecutionPolicy Bypass -File .\run_sharc_orbit.ps1
```

</details>

<details>
<summary><strong>Linux / macOS / WSL2</strong></summary>

```bash
cd /path/to/sharc-orbit          # WSL2: keep the clone under ~/…, not /mnt/c
export PYTHONPATH="$(pwd)"
.venv/bin/python -c "import src; print('src importable OK')"
.venv/bin/python -m streamlit run streamlit_app/app.py
```

Same URL: `http://localhost:8501`. On WSL2, a Windows browser can use that
loopback address.

</details>

**Your first run**

1. **Upload**: send the filing's SRS `.mdb` and its mask `.mdb` through the app.
   A system defined on the **Manual system** page can come as YAML + XML.
2. **Single-entry**: pick the system, keep the geometry source on *WCGA* and the
   other settings on their defaults, and start the run. The defaults follow the
   Recommendation.
3. **Status**: follow the progress and the log while the run works.
4. **Results**: the CCDF against the Article 22 limits, the Pass/Fail table
   (Table 17), the `summary.html` report and a zip with every file of the run.

For an aggregate study, select two or more systems on **Aggregate**, choose a
method and start it. Results then shows the aggregate CCDF with the
Resolution 76 curves for reference, without a Pass/Fail verdict.

The first numerical call in a session can take several extra seconds (Numba
JIT). Later calls of the same specialisation are faster. That delay is
expected.

Standalone (one machine) is the default. Distributed Ray is optional and
documented under [Distributed processing (Ray)](#distributed-processing-ray).

---

<a id="what-it-covers"></a>

## What SHARC-Orbit covers

SHARC-Orbit runs locally as a single-user app in the browser (Streamlit). The
numerical engine in [`src/`](src/) does the calculations; the app only
prepares the inputs, launches the runs and shows the results.

<details>
<summary><strong>Single-entry: Recommendation ITU-R S.1503-4</strong></summary>

- **Single-entry epfd↓** from SRS/ITU `.mdb` filings: worst-case geometry
  search (§D.3.1 WCGA), time simulation with the dual time step, Article 22
  limit check. The WCGA latitude sweep and the time simulation can be spread
  over a Ray cluster without changing the result.
- **Satellite selection by track duration (§D5.1.4.2)**: reads the §B3.3
  operating parameters (MIN_EXCLUDE / MIN_ELEV / MAX_CO_FREQ / MIN_DURATION)
  from the mask `.mdb` (`f_mask='R'`) or an uploaded XML. Whether §D5.1.4.1 or
  §D5.1.4.2 applies is decided by the filing data for each band, as the
  Recommendation requires, not by the user. Results and `summary.html` show the
  worst-per-level envelope across window sets and the Step 19/20 diagnostics.
- **Mutually exclusive configurations (SNS)**: reads `multi_config_type` /
  `nbr_config` / `orbit_set_id` and, for `'M'` filings, lets you pick which
  configuration to simulate, so distinct configurations are never summed into
  one constellation.
- **Results and report**: every finished run writes CCDF, histogram, time
  series, geometry and Table 17 files (CSV and PNG), a `summary.html`
  examination-style report (Pass/Fail statement, Table 17, CDF), an ITU-style
  XLSX workbook and a Download-all `.zip`.
- **Comparison with an external results `.mdb`**: upload SHARC or BR results
  databases on Results to overlay their CCDF curves and show their worst-case
  geometry beside the run's own.
- **Options outside the Recommendation** (off by default, saved with the run's
  settings): a *defined geometry* (one fixed earth-station/GSO point, to
  reproduce a published or reference run), the *territorial WCGA* (worst case
  searched only inside selected countries, with a per-orbit RAAN sweep), the
  S.1503-2 emulation and the other switches listed in
  [`ARCHITECTURE.md` §5.1](ARCHITECTURE.md#51-normative-flow).

</details>

<details>
<summary><strong>Aggregate: Resolution 76 studies</strong></summary>

- **Aggregation methods 1 to 4**: candidate ways of combining several systems,
  under discussion in ITU-R WP 4A. They can be spread over a Ray cluster. A
  method 3 joint run saves partial results as it goes, so cancelling a long run
  still leaves usable output.
- **Campaign launcher and dashboard**: queue several methods from one Article 22
  scenario or band selection, follow the runs and export the campaign workbook.
- **ES×GSO grid for one system** (on the Single-entry page): the epfd↓ of a
  single system over a grid of earth stations and GSO pointings, without the
  worst-case geometry search. It uses the aggregate machinery and is a study,
  not the Recommendation's examination.

</details>

<details>
<summary><strong>Supporting tools</strong></summary>

These tools prepare inputs or give context. They are not part of either
calculation.

- **Manual / parametric non-GSO systems**: define a system with no filing via a
  constellation-template wizard (Walker δ/★, equatorial ring, train, Molniya,
  Tundra, IGSO, multi-shell), edit the plane list, preview it on the 3D globe,
  attach a pfd mask and run it through the same engine as a filing; optionally
  save it as a real `.mdb` filing pair or as YAML + XML. A hypothetical system
  is not a filing, so its results describe a study case.
- **Parametric pfd-mask generator** (S.1503-4 Part C): build a pfd mask from
  beam parameters (Option 1 α×Δlon or Option 2 Az/El) with GSO-arc mitigation
  (beam-off / α-cutoff) and an operating-latitude band, and export C4.2 XML that
  the Manual system page accepts.
- **Mask viewer**: interactive view of a filed pfd mask.
- **Constellation / footprint viewer**: the constellation by Article 22
  scenario, with the satellites that emit in band (`grp ⋈ mask_lnk1`),
  per-satellite mask footprints and an emphasised equator. Built from a
  registered filing, no run needed.
- **National band occupancy**: any administration's licensed stations (upload
  your own table) plus any number of registered filing catalogues (an SRS from
  a BR IFIC ISO, or one you upload; the public weekly `ificXXXX.mdb` is not a
  source). Filter by source, country, orbit and letter band, and plot occupied
  bands and their common overlap.

</details>

> **Architecture:** for the design, the module layout and the data flow of the
> app and the engine, see [`ARCHITECTURE.md`](ARCHITECTURE.md).

---

<a id="troubleshooting"></a>

## Troubleshooting

<details>
<summary>Symptom / cause / fix (install, run, engine)</summary>

| Symptom | Cause | Fix |
|---|---|---|
| "0 notices detected" on Upload | unsupported/corrupt MDB, or `non_geo` absent | confirm the file is a valid SRS MDB |
| Streamlit very slow to start | Numba cold-start JIT | First call always takes 5–10 s extra; subsequent calls fast |
| Streamlit reads `/mnt/c` | repo in Windows filesystem | move to `~/projects/` inside WSL2 |
| ImportError `from src.X` / `No module named src` | PYTHONPATH not set, or not run from the repository root | Linux/macOS/WSL2: `export PYTHONPATH="$(pwd)"`. Windows: `$env:PYTHONPATH = (Get-Location).Path` |
| `No module named streamlit` / other import errors | venv missing the pinned deps | re-run `uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt` (or the Linux equivalent) |
| Run ends with "no valid geometry" | The WCG↓ search cleared no worst-case GSO geometry against the store criteria (min elevation ε₀, εGSO, exclusion angle α₀, PFD mask) under the current knobs — a legitimate outcome, not a crash | Relax the gating knobs named in the message (min elevation / exclusion angle), widen the geometry grid, or check the filing's band / mask |
| Manual system "invalid manual geometry" | A manual earth-station / GSO coordinate is out of range | Enter valid earth-station lat/lon and a valid GSO longitude on the Manual system page |
| Windows: `Remove-Item .venv` → "being used by another process" | Streamlit / a worker `python.exe` still holds files in `.venv` | Stop Streamlit (`Ctrl+C`), confirm with `Get-Process python`, then delete |
| Manual system → "Register as filing" writes YAML instead of `.mdb` | No JDK with `jdk.compiler` on PATH (a JRE is not enough) | Install a full JDK ([§ 1](#windows)); the YAML+XML fallback is otherwise fully functional |
| `winget` not recognized | App Installer is registered asynchronously after the first login — or, on Windows Server / Sandbox, is genuinely absent | Register it and reopen PowerShell: `Add-AppxPackage -RegisterByFamilyName -MainPackage Microsoft.DesktopAppInstaller_8wekyb3d8bbwe`. If it is truly absent, build a [portable WinGet](#winget-bootstrap) (no Administrator, no Microsoft Store needed). On Windows other than 10 / 11, also allow `aka.ms` and `download.microsoft.com` — see the [Restricted network](#firewall-allowlist) disclaimer |
| `winget` worked, then stopped being recognized mid-install | a `PATH` refresh from the registry dropped the session-only portable entry | re-add it: `$env:PATH = "$env:LOCALAPPDATA\WinGetPortable\x64;" + $env:PATH` |
| `git` / `gh` / `uv` not recognized (`CommandNotFoundException`) | `PATH` in this window is stale | re-run the last two lines of [§ 1a](#windows). Opening a new tab does **not** help: Windows Terminal tabs and the VS Code integrated terminal both inherit the environment of the app that is already running |
| `repository not found` | GitHub CLI not signed in, or org SSO not authorized | `gh auth status`, then `gh auth login --hostname github.com --git-protocol https --web`. Org uses SSO: `gh auth refresh -h github.com` and authorize in the browser |
| `Your local changes … would be overwritten` on pull | tracked files were edited locally | copy them aside or commit them on another branch, then pull again |
| `Not possible to fast-forward` | local `main` has commits GitHub does not | `git switch -c backup-local-main`, then ask whoever maintains the clone. Never force with plain `git pull` or `reset --hard` |
| `.venv` Python is not 3.12.3 | interpreter was upgraded or the venv was created with a different patch | Stop Streamlit first, then `Remove-Item -Recurse -Force .\.venv` and redo [§ 1c](#windows) |
| Port 8501 busy | another Streamlit (or process) already bound that port | append `--server.port 8502` to the run command and open `http://localhost:8502` |
| `Activate.ps1` blocked by ExecutionPolicy | activation is never needed | call `.venv\Scripts\python.exe` directly, or use the [start script](#optional-start-script) |
| Dependency compile error mentioning C/C++ | a wheel is missing for this platform and pip tries to build from source | Install **Microsoft Visual C++ Build Tools** — only if the error explicitly asks for it |

</details>

## Layout

<details>
<summary>Engine (<code>src/</code>) and UI (<code>streamlit_app/</code>) trees</summary>

Tags on the engine files: **[R]** single-entry calculation of Recommendation
ITU-R S.1503-4 · **[O]** option outside the Recommendation on the single-entry
path · **[S]** aggregate studies (Resolution 76) · **[T]** supporting tool.
`ARCHITECTURE.md` §2 explains the split and the few places where the two sides
still share code.

```
src/                            # numerical engine, pure Python — the UI wraps it
├── main.py                     # [R] WCG↓ pipeline entrypoint (ITU-R S.1503-4)
├── constants.py                # [R] physical constants + Earth model (S.1503-4)
├── coordinates.py              # [R] ECI / ECEF / LLA / topocentric transforms
├── orbit_propagator.py         # [R] Kepler + J2 propagator, Walker constellations
├── time_step.py                # [R] time-step + step-count (S.1503-4 §D.4)
├── geometry.py                 # [R] α / X angle + orbital geometry (Numba)
├── antenna.py                  # [R] ITU antenna patterns (GSO / BSS earth stations)
├── pfd_mask.py                 # [R] PFD mask read + interpolation (CSV / XML)
├── mask_converter.py           # [T] PFD mask α/Δlon ↔ Az/El conversion
├── mask_generator.py           # [T] parametric PFD mask generator (Part C: Az/El Option 2 + native α/Δlon Option 1)
├── wcg_search.py               # [R] Worst-Case Geometry search (S.1503-4 §D.3)
├── country_constrained_wcg.py  # [O] same §D.3.1 WCGA, ES restricted to country polygons (+ per-orbit RAAN sweep)
├── epfd_calculator.py          # [R] EPFD↓ computation + statistics — per-step §D5.1.4.1 path AND the §D5.1.4.2 windowed track-duration path (sliding windows, per-window CCDF envelope, or_rescues_capped); MIN_DURATION picks which
├── epfd_stream_accumulator.py  # [R] O(1)-memory streaming EPFD↓ accumulator
├── srs_reader.py               # [R] SRS/ITU .mdb reader (pure-Python access-parser; also YAML SRS-equivalent)
├── operating_params.py         # [R] §B3.3 non-GSO operating-parameter masks (MIN_EXCLUDE / MIN_ELEV / MAX_CO_FREQ / MIN_DURATION / MIN_ANGLE_AT_ES) + §B5.2 validation; read from the masks .mdb (f_mask='R' / mask_lnk3) or an uploaded XML — selects §D5.1.4.1 vs §D5.1.4.2 per band
├── constellation_templates.py  # [T] parametric NGSO patterns (Walker, ring, train, Molniya, Tundra, IGSO, multi-shell)
├── mdb_writer.py               # [T] write manual system → real JET4 .mdb pair (Java/Jackcess helper)
├── exceptions.py               # [R] domain exceptions (NoValidGeometry, InvalidManualGeometry)
├── article22_tables.py         # [R] ITU-R Article 22 EPFD↓ limits (Tables 22-1A..E)
├── resolution76_tables.py      # [S] ITU-R Resolution 76 aggregate EPFD limits
├── export_visualization.py     # [T] export results to CZML (CesiumJS viewer)
├── orbit_tracks_parquet.py     # [T] segmented ECEF orbit tracks → Parquet (CZML)
├── s1503_figure13_wcg_lon.py   # [R] S.1503-4 Figure 13 longitudinal WCG correction
├── launcher_ui.py              # [T] legacy standalone HTTP launcher (unused by Streamlit)
├── __init__.py                 # pins NUMBA_THREADING_LAYER=workqueue (fork-safe)
├── data/                       # normative limit tables (JSON, tracked)
│   ├── article22_limits.json
│   └── resolution76_limits.json
└── s1588_studies/              # [S] Resolution 76 Studies 1–3 (multi-system aggregation)
    ├── __init__.py             # public API re-exports (grid, convolution, percentiles, joint run)
    ├── runner.py               # fixed-geometry EPFD run (no WCG search)
    ├── single_pass.py          # tiled single-pass EPFD, shared propagation
    ├── multi_system.py         # joint N-system run, linear EPFD power sum
    ├── vectorized_kernel.py    # vectorized EPFD kernel (M points × N sats/step)
    ├── convolution.py          # CCDF convolution for multi-system (Studies 1–2)
    ├── percentiles.py          # normative percentiles (10/1/0.1/0.01%) from CCDF
    ├── geometry.py             # ES/GSO point descriptor + grid generation
    └── countries.py            # point-in-polygon country filter (GeoJSON); also used by the territorial WCGA [O]

streamlit_app/
├── app.py                  # entrypoint (sidebar label "SHARC-Orbit" via st.navigation)
├── __init__.py             # package marker — what makes `python -m streamlit_app.lib.job_runners.*` work
├── README.md               # UI-scoped notes (status, isolation rules)
├── pages/                  # multi-page (Streamlit convention)
│   ├── 0_Cluster.py        # Ray runtime config + node control
│   ├── 1_Upload.py
│   ├── 2_Uploads.py
│   ├── 3_Single_entry.py   # Single-system run (ITU-R S.1503-4; territorial WCGA via country pick)
│   ├── G_Country_Single_entry.py  # Redirect → Single-entry (legacy URL)
│   ├── H_National_Occupancy.py # National band occupancy (licensed table + SRS / Space IFIC SNS)
│   ├── 4_Aggregate.py      # Multi-system aggregation (4 methods under study)
│   ├── 5_Launcher.py       # Campaign launcher
│   ├── 6_Runs.py           # Run history (per-row Results/Status buttons)
│   ├── 7_Status.py         # Run progress + log stream
│   ├── 8_Results.py        # CCDF, percentiles, EPFD timeline, 3D globe
│   ├── 9_Campaign.py       # Campaign dashboard + XLSX export
│   ├── A_Help.py           # In-app manual (workflow, methods, glossary)
│   ├── B_Mask_Viewer.py    # Interactive PFD mask visualiser
│   ├── C_Constellation.py  # Constellation globe by Article 22 scenario (emitters via grp ⋈ mask_lnk1) + per-satellite mask footprints + equator graticule; runs off a filing, no run needed
│   ├── E_Manual_System.py  # Manual / parametric NGSO entry + template wizard + register-as-filing
│   └── F_Mask_Generator.py # Parametric PFD-mask generator (S.1503-4 Part C)
├── lib/
│   ├── __init__.py         # DATA_ROOT / DB_PATH / UPLOADS_DIR / RUNS_DIR / EXPORTS_DIR (created at import) + app_version()
│   ├── engine.py           # wraps ../src/ engine calls
│   ├── storage.py          # SQLite + filesystem persistence
│   ├── state.py            # st.session_state helpers + disk persistence
│   ├── plots.py            # Plotly chart factories (CCDF, EPFD, globe)
│   ├── band_chart.py       # ITU-style frequency-band occupancy strips
│   ├── freq_bands.py       # letter-band edges derived from the frequencies themselves (C from 3.4, Ku/Ka split at 17.7) + Article 22 presets — shared by the occupancy filters and the strips
│   ├── occupancy.py        # Licensed + ITU SNS catalogues, national band occupancy
│   ├── workers.py          # subprocess management for long runs
│   ├── launcher.py         # bridge worker ↔ DB ↔ filesystem
│   ├── filings.py          # SRS preview
│   ├── srs_inspect.py      # notice/mask listing + satellite count
│   ├── estimator.py        # runtime + workload estimator (auto-calibrated)
│   ├── exports.py          # XLSX exports (campaign reports + ITU-style per-run workbook)
│   ├── result_artifacts.py # per-run CSV/PNG artifacts (CCDF, histogram, timeseries, geometries, Table 17, maps)
│   ├── report.py           # S.1503-4 §D7.3 examination summary.html (statement + Table 17 + CDF)
│   ├── theme.py            # CSS overrides + Material Symbols
│   ├── widgets.py          # select_described (per-option hints) + confirm_delete_button (two-step delete, Uploads/Runs)
│   ├── art22_ui.py         # Article 22 scenario tree helpers (shared by 3/4/5)
│   ├── manual.py           # per-page contextual help snippets
│   ├── tour.py             # stateful guided tour across the workflow pages
│   ├── cluster.py          # Ray runtime + parallel dispatch + node control
│   ├── wcga_cluster.py     # Ray executor for the WCGA search (S.1503 §D.3)
│   ├── epfd_cluster.py     # Ray executor for the EPFD↓ time-chunk sweep
│   ├── hwinfo.py           # CPU/RAM detection for thread/worker budgeting
│   ├── mdb_results.py      # parse external results .mdb → CCDF overlay curves
│   ├── plan.py             # cost-aware LPT task ordering for cluster dispatch
│   └── job_runners/
│       ├── __init__.py            # worker contract: params JSON as argv[1], `PROGRESS:<float>` on stdout, artifacts under params['result_path']
│       ├── s1503_worker.py        # single-system worker
│       ├── country_wcg_worker.py  # territorial single-entry worker (WCGA with the ES domain ⊂ country polygons, per-orbit RAAN sweep)
│       └── s1588_worker.py        # multi-system worker (method_1..4)
├── static/topojson/        # vendored Plotly world map (served at /app/static/…),
│                           #   so geo charts never call out to cdn.plot.ly
├── data/                   # SQLite + uploads + runs + occupancy cache + cluster.json (gitignored)
├── tests/                  # pytest (42 modules: engine conformance + UI helpers)
│   ├── test_smoke.py       # end-to-end worker + storage
│   ├── test_time_step_s1503.py / test_dual_step_*.py  # §D.4 time-step + step count
│   ├── test_track_duration_s1503.py, test_operating_params.py   # §B3.3 masks + §D5.1.4.2
│   ├── test_figure13_wcg_lon.py, test_partial_snapshots.py, test_result_artifacts.py
│   ├── test_national_catalog.py, test_national_occupancy_page.py, test_letter_bands.py,
│   │     test_source_registry.py, test_earth_station_direction.py   # National occupancy
│   ├── test_mask_generator.py, test_pfd_mask_streaming.py, test_azel_vectorization.py
│   ├── test_multi_config.py, test_srs_mask_lnk1_config.py   # SNS 'M' configs + mask routing
│   ├── test_convolution_truncation.py, test_per_system_decomposition.py
│   └── test_hwinfo.py, test_cluster_lpt.py, test_mdb_results.py, test_band_chart.py, test_occupancy.py
└── .streamlit/config.toml  # theme, server settings — Streamlit loads it as the
                            #   *script-level* config (next to app.py), so it
                            #   applies even though you run from the repo root
```

Also at the repository root (outside the two trees above):

```
ARCHITECTURE.md                 # design, module layout, data flow
config.example.yaml             # example engine config for the CLI entrypoints
requirements.txt                # the pinned dependency list (no root pyproject.toml / uv.lock)
docs/                           # ITU recommendations, SRS schema notes, test fixtures
tools/jackcess/                 # Java/Jackcess helper: manual system → real JET4 .mdb pair
visualization/data/             # countries.geojson (country filter + country-constrained WCGA)
SHARC-Orbit_Windows_Installation.md   # pointer — Windows walkthrough lives in this README
```

</details>

### `data/` directory (runtime state — gitignored)

Created on first launch under `streamlit_app/data/`. Paths are defined in
`streamlit_app/lib/__init__.py` (`DB_PATH`, `UPLOADS_DIR`, `RUNS_DIR`,
`EXPORTS_DIR`). All produced artifacts are stored **per run** under
`runs/<run_id>/`.

<details>
<summary>Runtime <code>data/</code> directory (gitignored)</summary>

```
data/
├── sharc_orbit.db            # SQLite index: runs / systems / uploads
│                             #   (status, kind, params_json, result_path, …)
├── uploads/<upload_id>/      # uploaded SRS + mask filings (.mdb / .accdb / .xml)
├── runs/<run_id>/            # per-run artifacts
│   ├── params.json           # input parameters of the run
│   ├── summary.json          # quick metrics (compliance, max EPFD, percentiles)
│   ├── sim_data.json         # full result artifact read by the Results page:
│   │                         #   kind, wcg_source, CCDF, decimated EPFD↓ timeline, WCG,
│   │                         #   Article 22 / Resolution 76 detail, hardware, timing,
│   │                         #   dual_time_step { mode, fine_step_s, coarse_step_s,
│   │                         #   ncoarse, num_time_steps, n_fine_steps_executed,
│   │                         #   n_coarse_steps_executed, n_exec_steps }, plus
│   │                         #   country_constrained_wcg on territorial runs and the
│   │                         #   §D5.1.4.2 window block (per-window CCDFs,
│   │                         #   worst_window_index, diagnostics) on windowed runs
│   ├── ccdf_epfd.csv         # CCDF table (EPFD level vs % time exceeded) — A2.1 unit headers
│   ├── epfd_histogram.csv    # PDF/histogram behind the CCDF (0.1 dB bins, §D7.1.1)
│   ├── epfd_timeseries.csv   # decimated EPFD↓ vs time trace (→ .csv.gz over 50k pts)
│   ├── ccdf_per_system.csv   # method_3: each system's CCDF at the JOINT WCG geometry
│   │                         #   (a decomposition of the aggregate, not each system's own WCG)
│   ├── epfd_timeseries_per_system.csv  # method_3: per-system trace (→ .csv.gz over 50k pts)
│   ├── geometries.csv        # tested WCG geometries (ES lat/lon + GSO longitude)
│   ├── table17.csv           # §D7.3.2 Table 17 (per Article 22 point: Ji, Pi, Py, pass)
│   ├── timebase.csv          # §D4/§D4.7 sampling actually used (Δt fine/coarse, ncoarse,
│   │                         #   NSTEPS, steps executed) per system or joint
│   ├── ccdf.png              # CCDF curve image
│   ├── histogram.png         # histogram image
│   ├── map.png               # tested-geometry map (plate-carrée)
│   ├── summary.html          # §D7.3 examination summary (statement + Table 17 + CDF)
│   ├── country_constrained_wcg.json  # territorial runs only: countries, RAAN sweep,
│   │                         #   selected ES/GSO geometry
│   ├── partial/              # method_3 mid-run snapshots — never written to the run root,
│   │   │                     #   so a truncated CCDF cannot be mistaken for a final one
│   │   ├── wcg.json          #   joint WCG, as soon as the WCGA closes
│   │   ├── sim_data.partial.json  #   truncated CCDF + progress, flagged "partial": true
│   │   └── *.csv             #   ccdf_epfd / epfd_timeseries / *_per_system / geometries,
│   │                         #   same headers and units as a finished run (no PNGs)
│   ├── worker.log            # run log (streamed to the Status page)
│   └── worker.pid            # PID recorded at spawn and KEPT after the run — a liveness
│                             #   probe only; summary.json is the "done" marker
├── exports/                  # created at launch, currently unused — XLSX and ZIP are built
│                             #   in memory on demand (see below)
├── br_occupancy/             # National-occupancy catalogue cache. The name is kept from the
│   │                         #   Brazil-only version on purpose: renaming it would orphan the
│   │                         #   catalogues an installation has already indexed
│   ├── anatel/               #   extracted licensed-station CSVs (+ satelites.zip)
│   ├── sns/                  #   IFIC / BR IFIC ISO SRS databases (downloaded or uploaded)
│   ├── sources/              #   registered filing catalogues + index.json
│   └── *_meta.json, *_catalog.json  #   indexed catalogues + provenance
├── cluster.json              # Ray cluster mode + head endpoint
└── state_*.json              # persisted UI form / selection state
```

</details>

**`summary.json` is the completion marker.** A run that only has
`params.json` + `worker.pid` is still in progress (or failed before writing
results) — `worker.pid` is written once at spawn and never removed, so its
presence alone says nothing. A completed run has `summary.json`,
`sim_data.json` and `worker.log`, plus the per-run CSV/PNG artifacts and
`summary.html` above — written best-effort, so a plotting error never fails an
otherwise-finished run. A cancelled method_3 joint run still leaves usable
artifacts under `partial/`. The results `.xlsx` workbook and the Download-all
`.zip` are built on demand from the Results page, not stored on disk.

---

## Article 22 scenario selector

<details>
<summary>How the Article 22 downlink scenario tree is resolved</summary>

Single-entry (3), Aggregate (4) and the campaign Launcher (5) expose an
optional **Article 22 downlink scenario** tree (`lib/art22_ui.py`):
**EPFD↓ → service (FSS/BSS) → frequency run → option (ES antenna · ref BW ·
pattern)**, built from the filing's PFD bands (Single-entry) or the
**common** band across selected systems (Aggregate / Launcher). A chosen
leaf overrides Service / ES antenna / reference BW / simulation frequency
(Single-entry also pins the PFD `mask_id`); the Service + ES-antenna widgets
mirror it. Left on **Auto**, the engine auto-resolves the mask from
`mask_lnk1` precedence (`emi_rcp=E` → `grp_id` → `seq_no`; explicit choice
wins) and the limits per filing. The resolved normative config and a run
`timing` block are written into `sim_data.json` / `summary.json` and shown
on Results; the Runs **reload** restores the scenario.

</details>

---

## Isolation rules

<details>
<summary>What <code>streamlit_app/</code> may import (and the CI check)</summary>

`streamlit_app/` imports only from:

- Python stdlib
- The pip dependencies listed in `requirements.txt`
- The numerical engine at `../src/`

`streamlit_app/` **does not** import any client-server / auth stack
(FastAPI / SQLAlchemy / Authentik). The CI check below enforces it:

```bash
! grep -rE "from backend|import backend|fastapi|sqlalchemy|authentik|asyncpg|minio|httpx" \
    streamlit_app/lib streamlit_app/pages streamlit_app/app.py
```

</details>

---

---

## Distributed processing (Ray)

<details>
<summary>Standalone vs cluster, multi-machine setup, overlay networks, file shipping</summary>

Aggregate runs (methods 1–4) dispatch per-filing / per-geometry sub-sims
through `lib/cluster.py`. Two modes via the **Cluster** page:

| Mode | Use when |
|---|---|
| `standalone` (default) | One machine. Loops sequential. The engine already saturates local cores via Numba/joblib, so Ray adds no benefit here. |
| `cluster_client` | Multiple machines. Streamlit acts as the Ray driver and dispatches tasks to a Ray head daemon. |

Persistent config in `streamlit_app/data/cluster.json`. The Cluster
page is a 4-state machine (`STANDALONE` / `RAY CLUSTER ACTIVE` /
`RAY CLUSTER UNREACHABLE` / `RAY NOT INSTALLED`) — each state shows only
the action that makes sense from there.

### Multi-machine setup

The Cluster page wraps `ray start` so you usually don't need a
terminal.

1. **Head node** (the machine running Streamlit is a fine choice):
   Cluster → *Enable distributed mode* → fill `CPUs for head` (caps how
   many CPUs this node advertises to Ray), GCS / client / dashboard
   ports → **Start Ray head on this host**.

   The UI auto-switches persisted mode to `cluster_client` and points
   the driver at `ray://<HEAD_IP>:10001`. Head endpoint (IP, GCS
   address, dashboard URL) is displayed and persisted.

   Terminal equivalent:
   ```bash
   ray start --head --port=6379 --dashboard-host=0.0.0.0 --num-cpus=<N>
   ```

2. **Worker nodes.** On every worker:
   - Install Python with the **exact patch version** as the head — the cluster
     standardises on **3.12.3** (Ray compares `major.minor.micro` on every node
     and rejects a patch mismatch). Easiest: `uv python install 3.12.3`.
   - Install `ray[default]` matching the head's version **exactly**.
   - Network reachability to the head's GCS port (`6379` default).
   - Run: `ray start --address=<HEAD_IP>:6379` (optionally with
     `--num-cpus=N` to cap).
   - The repo and the uploaded MDBs do **not** need to live on the
     worker — Ray ships `src/`, `streamlit_app/` and the uploads
     directory automatically via `runtime_env` on the first task
     (see *File shipping* below).

3. Back on the head's UI, hit **Query status**. The Nodes table lists
   every alive worker (address, CPU, GPU, memory).

4. Launch an Aggregate run. The worker log shows `Ray active ·
   working_dir shipped: gcs://...` and tasks fan out.

5. **Tear down**: *Stop cluster & return to standalone* on each
   machine, or `ray stop` via SSH.

If the head dies between sessions, the UI lands on
`RAY CLUSTER UNREACHABLE` with three buttons — *Re-check*,
*Restart head*, *Return to standalone* — to recover.

### Overlay networks (VPN — Tailscale, Nebula, ZeroTier, WireGuard…)

When workers will reach the head through an overlay network rather
than the local LAN, Ray must advertise the **overlay IP** to peers —
not the default-route LAN IP it would auto-detect.

In the *Start Ray head* form, the **Bind IP (`--node-ip-address`)**
selector enumerates this host's IPv4 interfaces. Overlay-style
addresses in 100.64.0.0/10 (CGNAT range — what Tailscale and similar
overlays use) appear at the top of the list. Pick that entry and Ray
will:

- Bind GCS / object manager / Ray Client to that IP.
- Advertise it to every joining worker.

Workers must do the equivalent — when running `ray start` on a worker
host, pass its own overlay IP:

```bash
ray start --address=<HEAD_OVERLAY_IP>:6379 \
    --node-ip-address=<WORKER_OVERLAY_IP>
```

Tradeoffs vs LAN: no public ports, NAT traversal handled by the
overlay, workers can sit on any network — at the cost of ~5–15 ms
extra RTT and ~5–10 % bandwidth loss (WireGuard MTU 1280).
Irrelevant for the SHARC-Orbit workload — `working_dir` ships once
per content hash; tasks are CPU-bound, not network-bound.

The bind IP is persisted in `data/cluster.json` (`node_ip_address`)
and reused automatically when the UI restarts the head.

### File shipping (no manual rsync)

`cluster.uploads_runtime_env()` builds a Ray `runtime_env` that ships:

- `src/` and `streamlit_app/` as **`py_modules`** — engine + helpers
  importable on every Ray worker, even on a fresh remote host.
- `streamlit_app/data/uploads/` as **`working_dir`** — SRS/mask MDBs
  available to tasks at the worker's CWD.

Ray hashes the content, caches per node, and re-ships only when files
change. Default working_dir cap is raised from 100 MiB to **2 GiB** via
`RAY_RUNTIME_ENV_WORKING_DIR_UPLOAD_SIZE_LIMIT_BYTES`.

Filing paths in the worker payload are **relative** (`<upload_id>/<file>.MDB`).
The task resolver tries in order:
1. The driver's absolute path (works on single-machine).
2. CWD-relative path (Ray's extracted `working_dir`).
3. Worker's local `streamlit_app/data/uploads/<rel>` (manual rsync).

No need for usernames to match between head and workers.

### Thread pinning

Each Ray task is pinned to **1 thread per library** via env vars in
the runtime_env: `NUMBA_NUM_THREADS=1`, `OMP_NUM_THREADS=1`,
`MKL_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`.

This makes Ray's `num_cpus` cap = total active threads (no
oversubscription from Numba's internal threading).

### Parallelism per method

| Method | Tasks dispatched |
|---|---|
| method_1 | `N` filings (per-filing single-entry sim) |
| method_2 | `n_grid_points × N` (geometry × filing) |
| method_3 | joint sim sequential; post_sum `N` tasks parallel |
| method_4 | `N` WCGAs + `N × N` (WCG × filing) sims |

Each Ray task receives only JSON-serialisable dicts (filing payload
with relative paths + common params + lat/lon/gso_lon).

### Standalone fallback

If `ray` is not installed, or mode = `standalone`, every `parallel_*`
call collapses to a plain Python loop. The worker code path is the
same — only the dispatch wrapper changes. Develop locally without Ray,
turn it on when you need to spread the load across machines.

</details>

---

## Roadmap

<details>
<summary>Done and pending</summary>

Done:
- Ray distributed worker pool (method_1..4 dispatch via `lib/cluster.py`)
- Ray runtime_env shipping (`src/` + `streamlit_app/` as `py_modules`,
  `uploads/` as `working_dir`) — no manual rsync on worker hosts
- Cluster page state machine (Standalone / Active / Unreachable / Missing)
- Head daemon start/stop from the UI
- Bind IP picker for VPN / overlay networks (Tailscale, Nebula, …)
- Configurable WCG search & dual time-step controls (S.1503-4 §D.4.7)
- Per-geometry CCDF modals on the 3D globe (Single-entry / Aggregate)
- Calibrated runtime estimator using past runs
- In-app Help page + contextual `help_expander` on every workflow page
- Click-on-globe selects the matching geometry in the picker (Results)
- `finished_at` worker-emitted timestamp + duration column in Runs
- Timestamps stored in UTC, displayed in BRT (`storage.fmt_local`)
- Uploads: per-system orbital parameters + operating frequency bands
- Mask Viewer page — interactive PFD mask visualiser (heatmap + slice
  + calculator), ported from the legacy HTML viewer (minus mask
  conversion)
- Cross-page state (`current_system_id` / `current_mask_id` /
  `current_run_id`) — selecting on one page propagates to the others
- Manual / parametric NGSO systems (**Manual system** page): constellation-
  template wizard (Walker δ/★, equatorial ring, train, Molniya, Tundra, IGSO,
  multi-shell), editable plane list, 3D preview, attach a PFD mask, and launch
  EPFD↓ through the same engine path as MDB filings — plus register the system
  as a real `.mdb` filing pair (Java/Jackcess) or a YAML+XML filing
- Parametric PFD-mask generator (**Mask generator** page, S.1503-4 Part C):
  native Option 1 (α×Δlon) and Option 2 (Az/El) envelopes, GSO-arc mitigation
  (beam-off / α-cutoff) and operating-latitude band, round-trippable C4.2 XML
- SNS mutually-exclusive configurations: reads `multi_config_type` /
  `nbr_config` / `orbit_set_id`, shows an S/M badge on Single-entry, and lets
  you pick which orbit-set config is simulated (distinct 'M' configs are never
  summed)
- Per-run result artifacts + S.1503-4 §D7.3 report stack: CCDF / histogram /
  timeseries / geometries / Table 17 CSVs and PNGs, a `summary.html` (Pass/Fail
  statement + Table 17 + CDF), an ITU-style multi-sheet XLSX, and a
  Download-all `.zip` on Results
- **Constellation** viewer: per-Article-22-scenario view with the in-band
  emitters resolved from `grp ⋈ mask_lnk1`, per-satellite mask footprints and an
  emphasized-equator graticule — built from a filing, with no run
- Graceful `NoValidGeometry` outcome — structured diagnostics instead of a
  traceback when the WCG search clears no geometry
- **Territorial WCGA** on Single-entry — select countries under Geometry to
  restrict the ES domain; per-orbit RAAN sweep defaults off for repeating
  ground tracks (`f_stn_keep` + `rpt_period ≥ 1 h`) so a filed Earth-fixed
  track is preserved
- **Track-duration selection (§D5.1.4.2)** end to end: `src/operating_params.py`
  parses and validates the §B3.3 masks (from the masks `.mdb` `f_mask='R'` or an
  uploaded XML, validated at upload), the windowed engine runs one §D5.1.3
  timeline, and Results plus `summary.html` carry the worst-per-level envelope,
  the Step 19/20 diagnostics and the deviations block
- **National band occupancy** page, generalised from Brazil-only to any
  administration: upload a licensed-station table or refresh a published
  catalogue, register any number of SRS / BR IFIC catalogues side
  by side, and filter by source, country, orbit and letter band
- Ray executors for **single-entry** runs too — WCGA latitude sweep
  (`lib/wcga_cluster.py`) and EPFD↓ time-chunk sweep (`lib/epfd_cluster.py`)
- Mid-run snapshots for long joint runs (method_3): joint CCDF, time series,
  per-system curves and the joint WCG land in `partial/` as chunks complete and
  are flagged `partial`, so a cancelled run still yields usable output
- Compare a run against an external results `.mdb` — CCDF overlay plus the
  external file's WCG beside the run's own (`lib/mdb_results.py`)
- Per-run ITU-style XLSX in the BR EPFDResults layout: `run_def` / `result_def`
  (Ji, Pi — Article 22 + Resolution 76) / `results` (verdict + worst margin +
  Table 17) / `cdf` / `pdf` / per-point and per-system curves

Pending:
- Docker image for one-command worker deployment
- Campaign XLSX v2: the campaign workbook (`exports.campaign_to_xlsx`) is still
  a denormalised run/params dump and has no cross-method comparison sheet — the
  per-run workbook above is already done
- An ITU symbol table for National occupancy (names / ISO codes / ITU Region per
  symbol) so the country picker can show names and expand `XR1`/`XR2`/`XR3`/`XAA`
- Multi-user / auth gating (intentionally out of scope for this build)

</details>
