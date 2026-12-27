# E5 exact BSD local data (2026-12-27)

Status: internal local-data package. Exact integer invariants; real periods at 100-digit
decimal precision (not interval-certified). BSD remains OPEN.

## E5 = 1862a1

- Minimal model: `[1,0,1,-75,242]`, conductor 1862, discriminant `-182476`.
- Torsion: `Z/3`, order 3.
- Bad-prime Tamagawa numbers (PARI `elllocalred`):
  - p=2: `c_2 = 2` (I2 nonsplit per E5 audit);
  - p=7: `c_7 = 3` (IV);
  - p=19: `c_19 = 1` (I1 split).
- Tamagawa product: **6**.
- Real period:
  \[
  \Omega_E = 3.215194359743757043071803909773979314970290436126457434928685555913787751108637416759813526728728846\ldots
  \]
  (100-digit PARI value; connected real component; transcendental, not interval-certified here).
- Check: `ellbsd(E) = 2.143462906495838... = Omega_E * 6 / 3^2` to 80+ digits.

## E' = 1862a2

- Minimal model: `[1,0,1,170,1320]`, conductor 1862, discriminant `-1053981376`.
- Torsion: trivial, order 1.
- Bad-prime Tamagawa numbers:
  - p=2: `c_2 = 2`;
  - p=7: `c_7 = 3`;
  - p=19: `c_19 = 3`.
- Tamagawa product: **18**.
- Real period:
  \[
  \Omega_{E'} = 1.071731453247919014357267969924659771656763478708819144976228518637929250369545805586604508909576282\ldots
  \]
- Check: `ellbsd(E') = 19.29116615846254... = Omega_{E'} * 18 / 1^2` to 80+ digits.

Full JSON: `e5_bsd_local_data.json`. Raw PARI local type codes are recorded; E' Kodaira
labels were not inferred. The real period is exact as an integral but currently stored
as high-precision decimal, not a rigorous Arb enclosure.
