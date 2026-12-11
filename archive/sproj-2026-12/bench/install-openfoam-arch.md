---
tags: [install, howto]
---
# Installing OpenFOAM on the Arch laptop

> [!note] Decided 2026-12-11: ESI v2606
> The prof said any distribution is fine; we use **ESI v2606** (A1). Installed by `bench/build_openfoam.sh` (headless, waits for mains power, status in `~/OpenFOAM/build.status`). In v2606 the channel395 tutorial is named **`periodicPlaneChannel`**.

## Why build from source
The project means **changing OpenFOAM's code**, so you need your own source build. A packaged binary (e.g. the AUR `openfoam-com` package) is fine for a first look, but you cannot easily modify and rebuild it.

## Prerequisites (pacman)
```bash
sudo pacman -S --needed base-devel cmake openmpi fftw flex zlib python-matplotlib perf boost cgal
```
- On 2026-12-08 everything above was installed **except `perf`, `boost`, `cgal`**. `perf` is for profiling. `boost` and `cgal` are only for a few meshing tools that this project does not use, and the build should skip those tools if they are missing (check the build log for errors that mention CGAL).
- Optional profiling tool: **likwid**. Check `pacman -Si likwid` first; if it isn't in the repos, it's on the AUR.
- ParaView is not needed for benchmarking.

## ESI (openfoam.com) source build
```bash
mkdir -p ~/OpenFOAM && cd ~/OpenFOAM
# download OpenFOAM-v2606.tgz from https://dl.openfoam.com/source/v2606/
# (ThirdParty is optional and not needed here; Build.md names it ThirdParty-v2606.tar.gz)
tar xzf OpenFOAM-v2606.tgz
source ~/OpenFOAM/OpenFOAM-v2606/etc/bashrc
foamSystemCheck
cd $WM_PROJECT_DIR && ./Allwmake -j -s -l     # roughly 1-2 h; see doc/Build.md in the tree
```
- Check `doc/Build.md` in the source tree for the exact flags of your version; it is the authority, not this note.
- Uses the system OpenMPI by default (`WM_MPLIB=SYSTEMOPENMPI`).
- Default build is optimised (`WM_COMPILE_OPTION=Opt`).
- **Your login shell is zsh, and `etc/bashrc` is written for bash.** For an interactive OpenFOAM shell, put this in `~/.openfoamrc`:
  `source ~/.bashrc 2>/dev/null; source ~/OpenFOAM/OpenFOAM-v2606/etc/bashrc`
  and this in `~/.zshrc`: `alias of='bash --rcfile ~/.openfoamrc'`. Typing `of` then opens a bash shell with OpenFOAM loaded; `exit` returns to zsh.
- The `bench/` scripts do not need this: they load OpenFOAM themselves (`bench/foam_env.sh`).

## Foundation (openfoam.org) source build
Clone `OpenFOAM-14` and `ThirdParty-14` from github.com/OpenFOAM (14 is the latest, checked 2026-12-08), source `etc/bashrc`, then run `./Allwmake -j`. Note: since version 11, pimpleFoam is replaced by `foamRun` with the `incompressibleFluid` module. The kit's scripts handle both.

## Verify
```bash
bash bench/env_check.sh
cp -r $FOAM_TUTORIALS/incompressible/pimpleFoam/LES/channel395 /tmp/c395 && cd /tmp/c395 && ls
```
The tutorial path differs between versions; `env_check.sh` finds it for you.
