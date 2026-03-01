"""
beam_analysis.py - Simply supported beam analysis under uniform distributed load

Replicates the output of BEAMLOAD.f (Fortran 77, F.Kovacs, 1979).
Formulas from Roark's Formulas for Stress and Strain, 6th ed.
"""

from dataclasses import dataclass
import numpy as np


@dataclass
class BeamParams:
    span: float       # metres
    load: float       # N/m (UDL)
    e_modulus: float  # Pa
    inertia: float    # m^4 (second moment of area)
    sec_modulus: float # m^3 (section modulus = I/y)


@dataclass
class BeamResults:
    max_deflection: float  # m
    max_moment: float      # N·m
    max_shear: float       # N
    max_stress: float      # Pa


def analyse(params: BeamParams) -> BeamResults:
    """Compute peak values for a simply supported beam with UDL."""
    L = params.span
    w = params.load
    E = params.e_modulus
    I = params.inertia
    S = params.sec_modulus

    max_deflection = (5 * w * L**4) / (384 * E * I)
    max_moment     = (w * L**2) / 8
    max_shear      = (w * L) / 2
    max_stress     = max_moment / S

    return BeamResults(max_deflection, max_moment, max_shear, max_stress)


def deflection_at(x: np.ndarray, params: BeamParams) -> np.ndarray:
    """Deflection at position(s) x along the beam. Accepts scalar or ndarray."""
    L, w, E, I = params.span, params.load, params.e_modulus, params.inertia
    return (w * x * (L**3 - 2*L*x**2 + x**3)) / (24 * E * I)


def moment_at(x: np.ndarray, params: BeamParams) -> np.ndarray:
    """Bending moment at position(s) x. Accepts scalar or ndarray."""
    L, w = params.span, params.load
    return (w / 2) * (L*x - x**2)


def shear_at(x: np.ndarray, params: BeamParams) -> np.ndarray:
    """Shear force at position(s) x. Accepts scalar or ndarray."""
    return params.load * (params.span/2 - x)


def point_analysis(params: BeamParams, n_points: int = 10) -> np.ndarray:
    """
    Return array of shape (n_points+1, 4): x, deflection, moment, shear.
    Matches the point-by-point output of the original Fortran program.
    All physics functions are fully vectorised — no Python loops.
    """
    xs = np.linspace(0, params.span, n_points + 1)
    return np.column_stack([
        xs,
        deflection_at(xs, params),
        moment_at(xs, params),
        shear_at(xs, params),
    ])


def print_report(params: BeamParams, n_points: int = 10) -> None:
    results = analyse(params)

    print("\n  BEAM ANALYSIS RESULTS")
    print("  " + "-" * 40)
    print(f"  Span (m):         {params.span:10.4f}")
    print(f"  Load (N/m):       {params.load:10.4f}")
    print(f"  E-modulus (Pa):   {params.e_modulus:12.4e}")
    print(f"  I (m^4):          {params.inertia:12.4e}")
    print()
    print(f"  Max deflection (m):  {results.max_deflection:12.6f}")
    print(f"  Max moment (N-m):    {results.max_moment:12.2f}")
    print(f"  Max shear (N):       {results.max_shear:12.2f}")
    print(f"  Max bending stress:  {results.max_stress:12.4e}")

    pts = point_analysis(params, n_points)
    print("\n  POINT ANALYSIS")
    print(f"  {'x(m)':>10}  {'deflect(m)':>12}  {'moment(N-m)':>12}  {'shear(N)':>12}")
    for row in pts:
        print(f"  {row[0]:10.4f}  {row[1]:12.6f}  {row[2]:12.2f}  {row[3]:12.2f}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        # Read from file (same format as Fortran stdin)
        try:
            with open(sys.argv[1]) as f:
                lines = [l.strip() for l in f if l.strip()]
            if len(lines) < 5:
                print(f"Error: input file must have at least 5 lines (span, load, E, I, S)", file=sys.stderr)
                sys.exit(1)
            params = BeamParams(
                span        = float(lines[0]),
                load        = float(lines[1]),
                e_modulus   = float(lines[2]),
                inertia     = float(lines[3]),
                sec_modulus = float(lines[4]),
            )
            n_pts = int(lines[5]) if len(lines) > 5 else 10
        except (ValueError, IndexError) as exc:
            print(f"Error parsing input file: {exc}", file=sys.stderr)
            sys.exit(1)
    else:
        # Example: 6m steel beam, 5 kN/m UDL, 200 GPa, IPE 200 section
        params = BeamParams(
            span        = 6.0,
            load        = 5000.0,
            e_modulus   = 200e9,
            inertia     = 1.943e-5,
            sec_modulus = 1.943e-4,
        )
        n_pts = 10

    print_report(params, n_pts)
