# Sourced (not run) by the bench scripts: load OpenFOAM if the calling shell has not,
# so the scripts work from zsh, cron or Claude Code without `source etc/bashrc` first.
# Picks FOAM_BASHRC if set, else the last match of the usual install locations.
# OpenFOAM's etc/bashrc is written for bash: that is why this runs inside bash scripts.
if [ -z "${WM_PROJECT_VERSION:-}" ]; then
  _foam_rc=${FOAM_BASHRC:-}
  if [ -z "$_foam_rc" ]; then
    for _c in "$HOME"/OpenFOAM/OpenFOAM-*/etc/bashrc /opt/OpenFOAM/OpenFOAM-*/etc/bashrc \
              /usr/lib/openfoam/openfoam*/etc/bashrc; do
      [ -f "$_c" ] && _foam_rc=$_c
    done
  fi
  if [ -n "$_foam_rc" ] && [ -f "$_foam_rc" ]; then
    _foam_opts=$-; set +eu                 # etc/bashrc is not written for set -eu
    . "$_foam_rc" >/dev/null 2>&1 || true
    case $_foam_opts in *e*) set -e ;; esac
    case $_foam_opts in *u*) set -u ;; esac
    if [ -n "${WM_PROJECT_VERSION:-}" ]; then
      echo "[foam_env] loaded OpenFOAM $WM_PROJECT_VERSION from $_foam_rc" >&2
    else
      echo "[foam_env] sourcing $_foam_rc did not set WM_PROJECT_VERSION" >&2
    fi
  fi
  unset _foam_rc _c _foam_opts
fi
