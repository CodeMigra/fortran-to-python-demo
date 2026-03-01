      PROGRAM BEAMLOAD
C     ----------------------------------------------------------------
C     Beam deflection and stress analysis - simply supported beam
C     with uniformly distributed load (UDL)
C     Formula source: Roark's Formulas for Stress and Strain, 6th ed.
C     Written: 1979, F.Kovacs, Structural Analysis Dept.
C     ----------------------------------------------------------------
      IMPLICIT NONE

      REAL*8 SPAN, LOAD, EMOD, INERT
      REAL*8 MAXDEF, MAXMOM, MAXSHR, MAXSTR
      REAL*8 SECMOD
      INTEGER NPTS, I
      REAL*8 X, DEFLECT, MOMENT, SHEAR
      REAL*8 PI
      PARAMETER (PI = 3.14159265358979D0)

      COMMON /MATPROP/ EMOD
      COMMON /GEOM/    SPAN, INERT, SECMOD

C     Read problem parameters from unit 5 (stdin)
      READ(5, 100) SPAN
      READ(5, 100) LOAD
      READ(5, 100) EMOD
      READ(5, 100) INERT
      READ(5, 100) SECMOD
      READ(5, 110) NPTS
 100  FORMAT(F12.4)
 110  FORMAT(I6)

C     Maximum deflection at midspan: delta_max = 5wL^4 / 384EI
      MAXDEF = (5.0D0 * LOAD * SPAN**4) / (384.0D0 * EMOD * INERT)

C     Maximum moment at midspan: M_max = wL^2 / 8
      MAXMOM = (LOAD * SPAN**2) / 8.0D0

C     Maximum shear at supports: V_max = wL / 2
      MAXSHR = (LOAD * SPAN) / 2.0D0

C     Maximum bending stress: sigma = M / S
      MAXSTR = MAXMOM / SECMOD

C     Write summary header to unit 6 (stdout)
      WRITE(6, 200)
      WRITE(6, 210) SPAN, LOAD, EMOD, INERT
      WRITE(6, 220) MAXDEF, MAXMOM, MAXSHR, MAXSTR
 200  FORMAT(/'  BEAM ANALYSIS RESULTS'/'  ', 40('-'))
 210  FORMAT('  Span (m):         ', F10.4/
     &       '  Load (N/m):       ', F10.4/
     &       '  E-modulus (Pa):   ', E12.4/
     &       '  I (m^4):          ', E12.4)
 220  FORMAT('  '/
     &       '  Max deflection (m):  ', F12.6/
     &       '  Max moment (N-m):    ', F12.2/
     &       '  Max shear (N):       ', F12.2/
     &       '  Max bending stress:  ', E12.4)

C     Point-by-point deflection and moment along beam
      WRITE(6, 300)
 300  FORMAT(/'  POINT ANALYSIS'/'  ',6X,'x(m)',8X,'deflect(m)',
     &       6X,'moment(N-m)',6X,'shear(N)')

      DO 400 I = 0, NPTS
          X = SPAN * DBLE(I) / DBLE(NPTS)

C         Deflection: delta(x) = wx(L^3 - 2Lx^2 + x^3) / 24EI
          DEFLECT = (LOAD * X * (SPAN**3 - 2.0D0*SPAN*X**2 + X**3))
     &              / (24.0D0 * EMOD * INERT)

C         Moment: M(x) = w/2 * (Lx - x^2)
          MOMENT = (LOAD / 2.0D0) * (SPAN*X - X**2)

C         Shear: V(x) = w(L/2 - x)
          SHEAR = LOAD * (SPAN/2.0D0 - X)

          WRITE(6, 310) X, DEFLECT, MOMENT, SHEAR
 310      FORMAT('  ', F10.4, 3X, F12.6, 3X, F12.2, 3X, F12.2)
 400  CONTINUE

      STOP
      END
