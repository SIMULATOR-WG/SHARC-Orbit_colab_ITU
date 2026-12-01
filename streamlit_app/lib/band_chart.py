"""band_chart.py — ITU-style frequency band occupancy strips.

Reproduces the look of the ITU "Network Structure Navigation" panel: one
gray track per row with green segments where the notice declares bands,
"Lower / Upper" MHz labels and a "(N bands)" count. Two layouts:

* ``shared_scale=False`` (ITU-faithful, single system): each row is scaled to
  its own min–max — Tx and Rx bands far apart both fill their track, exactly
  like the ITU panel.
* ``shared_scale=True`` (aggregate): every row shares one frequency axis so
  cross-system overlap is visible; an optional vertical marker pins the
  selected simulation frequency across all rows.

Pure HTML/CSS rendered via ``st.markdown`` — no plotting dependency. All
segments use a single green (identity lives in the row label, never in a
hue); the "common overlap" row is set apart structurally (ring + bold
label), and the frequency marker is the amber status color. Native
``title`` tooltips carry the exact ranges.

``subbands=True`` appends a "Sub-band combinations" row: the axis is cut at
every edge of every row's bands, and each piece is shaded by how many rows
occupy it (one hue, darkest = all of them); its tooltip names them.
"""
from __future__ import annotations

import html as _html

import streamlit as st

from .freq_bands import LETTER_BANDS, letter_bands_for

_GREEN = "#5eb37a"          # occupied band segment (single data hue)
_GREEN_SOFT = "rgba(94, 179, 122, 0.45)"  # PFD-fallback fill (labeled as such)
_TRACK = "rgba(124, 141, 176, 0.16)"       # empty track
_MARKER = "#fbbf24"         # pinned simulation frequency (status/warn hue)

_CSS = """
<style>
.so-bandchart { margin: 4px 0 10px; }
.so-bc-title { font-size: var(--so-fs-h3, 16px); font-weight: 600;
               color: var(--so-accent, #4fd1c5); margin: 0 0 6px; }
.so-bc-head { display: flex; justify-content: space-between;
              font-size: var(--so-fs-caption, 12px); font-weight: 600;
              color: var(--so-accent, #4fd1c5); margin: 0 0 2px; }
.so-bc-row { display: flex; align-items: flex-start; gap: 12px;
             margin: 7px 0; }
.so-bc-label { flex: 0 0 230px; font-size: var(--so-fs-small, 13px);
               line-height: 1.25; padding-top: 1px;
               overflow-wrap: anywhere; }
.so-bc-label .so-bc-sub { display: block;
                          font-size: var(--so-fs-caption, 12px);
                          opacity: 0.65; }
.so-bc-body { flex: 1 1 auto; min-width: 0; }
.so-bc-track { position: relative; height: 18px; border-radius: 4px;
               background: %(track)s; overflow: hidden; }
.so-bc-seg { position: absolute; top: 0; bottom: 0; border-radius: 4px;
             background: %(green)s; min-width: 3px; }
.so-bc-seg.pfd { background: %(green_soft)s;
                 outline: 1px dashed %(green)s; outline-offset: -1px; }
.so-bc-row.common .so-bc-track { outline: 1px solid var(--so-accent, #4fd1c5);
                                 outline-offset: 1px; }
.so-bc-row.common .so-bc-label { font-weight: 700; }
.so-bc-row.subbands .so-bc-label { font-weight: 700; }
.so-bc-sb { position: absolute; top: 0; bottom: 0; min-width: 2px;
            background: %(green)s;
            box-shadow: inset -1px 0 0 rgba(10, 14, 23, 0.85);
            font-size: 11px; line-height: 18px; text-align: center;
            font-weight: 600; overflow: hidden; white-space: nowrap; }
.so-bc-marker { position: absolute; top: -2px; bottom: -2px; width: 2px;
                background: %(marker)s; border-radius: 1px; }
.so-bc-under { display: flex; justify-content: space-between;
               font-size: var(--so-fs-caption, 12px);
               color: var(--so-text, #e6eaf2); opacity: 0.8;
               margin-top: 2px; }
.so-bc-axis { display: flex; justify-content: space-between;
              font-size: var(--so-fs-caption, 12px); font-weight: 600;
              margin-top: 4px; }
.so-bc-legend { font-size: var(--so-fs-caption, 12px); opacity: 0.75;
                margin-top: 6px; }
.so-bc-chip.ramp { width: 34px; }
.so-bc-chip { display: inline-block; width: 10px; height: 10px;
              border-radius: 2px; vertical-align: -1px; margin-right: 4px; }
</style>
""" % {"track": _TRACK, "green": _GREEN, "green_soft": _GREEN_SOFT,
       "marker": _MARKER}


def _fmt_mhz(freq_ghz: float) -> str:
    """17.8 GHz → \"17 800 MHz\" (thin-space thousands, ITU-panel style)."""
    mhz = float(freq_ghz) * 1000.0
    txt = f"{mhz:,.0f}" if abs(mhz - round(mhz)) < 5e-3 else f"{mhz:,.2f}"
    return txt.replace(",", " ") + " MHz"


def _band_suffix(lo: float, hi: float) -> str:
    """" · Ku" for a segment inside Ku, " · Ku/Ka" for one that straddles.

    A frequency range on its own says little to a reader scanning a chart; the
    letter is how the band gets named in conversation. Empty when the range
    falls in no known band, so the tooltip degrades to the numbers alone.
    """
    lo, hi = float(lo), float(hi)
    if hi <= lo:
        # A marker is a single frequency, and a zero-width interval intersects
        # nothing. Name the band that contains it instead.
        names = [n for n, b_lo, b_hi in LETTER_BANDS if b_lo <= lo < b_hi]
    else:
        names = letter_bands_for([(lo, hi)])
    return f" · {'/'.join(names)}" if names else ""


def _seg_html(lo: float, hi: float, x0: float, x1: float,
              kind: str, full: "tuple[float, float] | None" = None) -> str:
    """One drawn segment. ``full`` are its real edges when ``lo``/``hi`` are clipped.

    The tooltip must state the assignment, not the part of it that survived the
    axis. Clipping and then reading the edges back off the drawn rectangle made
    a 15–20 GHz assignment announce itself as starting at 17.7 under a Ka axis.
    """
    span = max(x1 - x0, 1e-12)
    left = (lo - x0) / span * 100.0
    width = max((hi - lo) / span * 100.0, 0.15)
    t_lo, t_hi = (full if full is not None else (lo, hi))
    tip = f"{_fmt_mhz(t_lo)} – {_fmt_mhz(t_hi)}{_band_suffix(t_lo, t_hi)}"
    if full is not None and (t_lo < lo - 1e-12 or t_hi > hi + 1e-12):
        tip += f" (shown {_fmt_mhz(lo)} – {_fmt_mhz(hi)})"
    tip = _html.escape(tip)
    cls = "so-bc-seg pfd" if kind == "pfd" else "so-bc-seg"
    return (f'<div class="{cls}" style="left:{left:.3f}%;'
            f'width:{width:.3f}%;" title="{tip}"></div>')


def subband_segments(
    sets: "list[tuple[str, list[tuple[float, float]]]]",
) -> "list[dict]":
    """Every sub-band the sets use, with which of them use it.

    ``sets`` is ``[(name, [(lo, hi), ...]), ...]``. The frequency axis is cut
    at every edge of every set; each piece between two cuts that at least one
    set occupies is a sub-band. Neighbouring pieces held by exactly the same
    sets are joined, so a cut only appears where the combination changes.
    One sweep over the edges, so it holds for hundreds of systems.

    Returns ``[{"lo", "hi", "members": (idx, ...), "names": [str, ...]}]``
    sorted by frequency; ``members`` index into ``sets``.
    """
    events: "dict[float, list[tuple[int, int]]]" = {}
    for k, (_name, ivs) in enumerate(sets):
        for lo, hi in ivs or []:
            lo, hi = float(lo), float(hi)
            if hi > lo:
                events.setdefault(lo, []).append((+1, k))
                events.setdefault(hi, []).append((-1, k))
    xs = sorted(events)
    # A counter, not a set: one system's own unmerged ranges may overlap.
    depth: "dict[int, int]" = {}
    out: "list[dict]" = []
    for x, nxt in zip(xs, xs[1:] + [None]):
        for sign, k in events[x]:
            depth[k] = depth.get(k, 0) + sign
        if nxt is None:
            continue
        members = tuple(sorted(k for k, d in depth.items() if d > 0))
        if not members:
            continue
        if (out and out[-1]["members"] == members
                and abs(out[-1]["hi"] - x) < 1e-12):
            out[-1]["hi"] = nxt
            continue
        out.append({"lo": x, "hi": nxt, "members": members,
                    "names": [sets[k][0] for k in members]})
    return out


def _sb_alpha(n: int, n_total: int) -> float:
    """Shade of a sub-band used by ``n`` of ``n_total``: faint → solid."""
    if n_total <= 1:
        return 1.0
    return 0.22 + 0.78 * (n - 1) / (n_total - 1)


def _sb_html(seg: dict, lo: float, hi: float, x0: float, x1: float,
             n_total: int, max_names: int = 8) -> str:
    """One drawn sub-band (``lo``/``hi`` may be trimmed to the axis)."""
    span = max(x1 - x0, 1e-12)
    left = (lo - x0) / span * 100.0
    width = max((hi - lo) / span * 100.0, 0.15)
    n = len(seg["members"])
    a = _sb_alpha(n, n_total)
    names = seg["names"]
    who = [f"• {x}" for x in names[:max_names]]
    if len(names) > max_names:
        who.append(f"… +{len(names) - max_names} more")
    t_lo, t_hi = seg["lo"], seg["hi"]
    lines = [
        f"{_fmt_mhz(t_lo)} – {_fmt_mhz(t_hi)}{_band_suffix(t_lo, t_hi)}"
        f" ({(t_hi - t_lo) * 1000.0:,.3f} MHz)",
        f"{n} of {n_total} system{'s' if n_total != 1 else ''}:",
        *who,
    ]
    # A line break inside a title attribute is a character reference.
    tip = "&#10;".join(_html.escape(x) for x in lines)
    # The count is written on the piece when there is room for it; dark ink on
    # the solid end of the ramp, light ink on the faint end.
    txt = str(n) if width >= 2.2 else ""
    # Shade on the background only: an ``opacity`` would fade the count too.
    ink = "#0a0e17" if a >= 0.6 else "var(--so-text, #e6eaf2)"
    return (f'<div class="so-bc-sb" style="left:{left:.3f}%;width:{width:.3f}%;'
            f'background:rgba(94, 179, 122, {a:.3f});color:{ink};" '
            f'title="{tip}">{txt}</div>')


def clip_bands(
    bands: "list[tuple[float, float]]",
    span: "tuple[float, float] | None",
) -> "list[tuple[float, float]]":
    """Bands trimmed to ``span``; those entirely outside it disappear.

    Trimming rather than hiding keeps a partially covered assignment visible,
    which is the honest picture: the system does occupy that much of the band
    on screen, and the tooltip still carries its real edges.
    """
    if span is None:
        return list(bands)
    lo, hi = float(span[0]), float(span[1])
    if hi < lo:
        lo, hi = hi, lo
    out = []
    for a, b in bands:
        a, b = max(float(a), lo), min(float(b), hi)
        if b > a:
            out.append((a, b))
    return out


def bands_chart_html(
    rows: "list[dict]",
    *,
    title: str | None = None,
    shared_scale: bool = True,
    marker_ghz: float | None = None,
    marker_label: str | None = None,
    span_ghz: "tuple[float, float] | None" = None,
    subbands: bool = False,
    subbands_label: str = "Sub-band combinations",
) -> str:
    """Build the chart HTML.

    ``rows``: ``[{"label": str, "bands": [(lo_ghz, hi_ghz), ...],
    "kind": "tx"|"pfd"|"common", "sublabel": str|None}, ...]``. Bands must be
    disjoint & sorted (use ``art22_ui.merge_intervals``). Empty ``bands`` →
    gray track + "(0 bands)", like the ITU ISL row.

    ``span_ghz`` pins the axis to an explicit range instead of the extent of
    the data. Everything outside is trimmed away, so a chart of systems that
    also hold C-band assignments can be read at Ka resolution rather than being
    squeezed into the right-hand tenth of the track.

    ``subbands`` (shared scale only) appends one row cut into every sub-band
    the non-common rows use, shaded by how many of them occupy each piece
    (see ``subband_segments``). Computed on the untrimmed bands, so a tooltip
    states the real sub-band even when the axis trims it.
    """
    sb_segs: "list[dict]" = []
    sb_total = 0
    if subbands and shared_scale:
        _sets = [(str(r.get("label") or ""), list(r.get("bands") or []))
                 for r in rows if r.get("kind") != "common"]
        sb_total = len(_sets)
        sb_segs = subband_segments(_sets)
    if span_ghz is not None:
        # Keep the untrimmed edges beside the trimmed ones: the drawing uses the
        # trimmed pair, the tooltip states the real assignment.
        rows = [{**r, "bands": clip_bands(list(r.get("bands") or []), span_ghz),
                 "_full_bands": list(r.get("bands") or [])}
                for r in rows]
    all_edges = [e for r in rows for b in r.get("bands") or [] for e in b]
    if marker_ghz is not None:
        all_edges.append(float(marker_ghz))
    parts = [_CSS, '<div class="so-bandchart">']
    if title:
        parts.append(f'<div class="so-bc-title">{_html.escape(title)}</div>')
    if not all_edges:
        msg = ("No declared band in the selected range."
               if span_ghz is not None else "No declared band.")
        parts.append(f'<div class="so-bc-legend">{msg}</div></div>')
        return "".join(parts)

    if span_ghz is not None:
        gmin, gmax = sorted((float(span_ghz[0]), float(span_ghz[1])))
        if gmax <= gmin:
            gmax = gmin + 1e-6
    else:
        gmin, gmax = min(all_edges), max(all_edges)
        pad = max((gmax - gmin) * 0.015, 1e-6)
        gmin, gmax = gmin - pad, gmax + pad

    if not shared_scale:
        parts.append('<div class="so-bc-head" style="margin-left:242px">'
                     '<span>Lower</span><span>Frequency limits</span>'
                     '<span>Upper</span></div>')

    for r in rows:
        bands = list(r.get("bands") or [])
        kind = str(r.get("kind") or "tx")
        row_cls = "so-bc-row common" if kind == "common" else "so-bc-row"
        sub = r.get("sublabel")
        label = _html.escape(str(r.get("label") or ""))
        if sub:
            label += f'<span class="so-bc-sub">{_html.escape(str(sub))}</span>'
        if shared_scale:
            x0, x1 = gmin, gmax
        elif bands:
            lo_r = min(b[0] for b in bands)
            hi_r = max(b[1] for b in bands)
            pad_r = max((hi_r - lo_r) * 0.005, 1e-6)
            x0, x1 = lo_r - pad_r, hi_r + pad_r
        else:
            x0, x1 = gmin, gmax
        _full = list(r.get("_full_bands") or [])

        def _origin(lo: float, hi: float) -> "tuple[float, float] | None":
            """The untrimmed band a drawn segment came from, if it was trimmed."""
            for a, b in _full:
                if a <= lo + 1e-12 and hi <= b + 1e-12:
                    return (a, b)
            return None

        segs = "".join(_seg_html(lo, hi, x0, x1, kind, _origin(lo, hi))
                       for lo, hi in bands)
        if marker_ghz is not None and x0 <= float(marker_ghz) <= x1:
            mpos = (float(marker_ghz) - x0) / (x1 - x0) * 100.0
            _mk = float(marker_ghz)
            mtip = _html.escape(
                marker_label or f"{_fmt_mhz(_mk)}{_band_suffix(_mk, _mk)}"
            )
            segs += (f'<div class="so-bc-marker" style="left:{mpos:.3f}%;"'
                     f' title="{mtip}"></div>')
        under = ""
        if not shared_scale:
            lo_txt = _fmt_mhz(min(b[0] for b in bands)) if bands else "—"
            hi_txt = _fmt_mhz(max(b[1] for b in bands)) if bands else "—"
            under = (f'<div class="so-bc-under"><span>{lo_txt}</span>'
                     f'<span>({len(bands)} band{"s" if len(bands) != 1 else ""})'
                     f'</span><span>{hi_txt}</span></div>')
        else:
            under = (f'<div class="so-bc-under"><span></span>'
                     f'<span>({len(bands)} band{"s" if len(bands) != 1 else ""})'
                     f'</span><span></span></div>')
        parts.append(
            f'<div class="{row_cls}">'
            f'<div class="so-bc-label">{label}</div>'
            f'<div class="so-bc-body"><div class="so-bc-track">{segs}</div>'
            f'{under}</div></div>'
        )

    if sb_total >= 2:
        x0, x1 = gmin, gmax
        drawn = []
        for seg in sb_segs:
            lo, hi = seg["lo"], seg["hi"]
            if span_ghz is not None:
                lo, hi = max(lo, x0), min(hi, x1)
                if hi <= lo:
                    continue
            drawn.append(_sb_html(seg, lo, hi, x0, x1, sb_total))
        n_shown = len(drawn)
        n_combo = len({seg["members"] for seg in sb_segs
                       if seg["hi"] > x0 and seg["lo"] < x1})
        if marker_ghz is not None and x0 <= float(marker_ghz) <= x1:
            mpos = (float(marker_ghz) - x0) / (x1 - x0) * 100.0
            drawn.append(f'<div class="so-bc-marker" style="left:{mpos:.3f}%;">'
                         '</div>')
        parts.append(
            '<div class="so-bc-row subbands">'
            f'<div class="so-bc-label">{_html.escape(subbands_label)}'
            '<span class="so-bc-sub">shade = how many systems use it</span>'
            '</div>'
            f'<div class="so-bc-body"><div class="so-bc-track">{"".join(drawn)}'
            '</div><div class="so-bc-under"><span></span>'
            f'<span>({n_shown} sub-band{"s" if n_shown != 1 else ""} · '
            f'{n_combo} combination{"s" if n_combo != 1 else ""})</span>'
            '<span></span></div></div></div>'
        )

    if shared_scale:
        mid = ""
        if marker_ghz is not None:
            mid = (f'<span style="color:{_MARKER}">▲ '
                   + _html.escape(marker_label or _fmt_mhz(float(marker_ghz)))
                   + "</span>")
        parts.append(
            f'<div class="so-bc-axis" style="margin-left:242px">'
            f'<span>{_fmt_mhz(gmin)}</span>{mid}<span>{_fmt_mhz(gmax)}</span>'
            f'</div>'
        )

    legend = (f'<span class="so-bc-chip" style="background:{_GREEN}"></span>'
              "declared band")
    if any((r.get("kind") == "pfd") for r in rows):
        legend += (f' &nbsp; <span class="so-bc-chip" '
                   f'style="background:{_GREEN_SOFT};outline:1px dashed '
                   f'{_GREEN}"></span>PFD mask band')
    if sb_total >= 2:
        legend += (f' &nbsp; <span class="so-bc-chip ramp" style="background:'
                   f'linear-gradient(90deg, rgba(94,179,122,{_sb_alpha(1, sb_total):.2f}),'
                   f' {_GREEN})"></span>sub-band used by 1 → {sb_total} systems')
    if marker_ghz is not None:
        legend += (f' &nbsp; <span class="so-bc-chip" '
                   f'style="background:{_MARKER}"></span>simulation frequency')
    parts.append(f'<div class="so-bc-legend">{legend}</div>')
    parts.append("</div>")
    return "".join(parts)


def st_bands_chart(rows: "list[dict]", **kwargs) -> None:
    """Render the occupancy chart into the current Streamlit container."""
    st.markdown(bands_chart_html(rows, **kwargs), unsafe_allow_html=True)
