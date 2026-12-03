# Orca #1325: executable proof of the black-color floor

This closes a specific gap in [PR #1325](https://github.com/Snapmaker/OrcaSlicer/pull/1325):
its Catch2 test verifies the G-code export flag but could not link the actual color
helper because the GUI library introduces conflicting nanosvg definitions.
The user's requirement is [a readable black job preview](https://forum.snapmaker.com/t/44554).

## Reproduce

With Python 3 and a C++17 compiler, from this repository:

```sh
python3 tests/prove_orca_thumbnail.py /tmp/orca-thumbnail-proof
# Optional: universalmutator 1.14.1 installed, isolated generated sources only.
python3 tests/prove_orca_thumbnail.py /tmp/orca-thumbnail-mutation --mutate
```

Both destination folders must be new. The script downloads four files at each pinned
revision and records URLs and SHA-256 hashes in `manifest.json`. It compiles the
original `ColorRGBA` header and float constructor, original constants and color
helper, plus the original floor selector and color-helper call from `GLCanvas3D`.
The adapter supplies just the input color and two boolean flags; it does not
reimplement the color transform. Extraction fails if a source block is missing or
ambiguous. Compile failures and runtime failures are separate outcomes.

## Results

- Stock `5e55489d183760c465c1fa114989c421c64e9b6c`: 50 checks, 12 channel failures
  across four G-code dark-color cases. Black remains 0.2 instead of 0.4; grey 0.3
  remains 0.3 instead of 0.4. The other mode combinations retain their old behavior.
- PR `22ea9a9a38c7d452ff1e2156fa76e5af0d9e13b3`: 50 checks, zero failures.
- Cases cover black, dark grey between the floors, partially transparent black,
  alpha immediately below and exactly at 0.1, each RGB channel at the floor and
  above it, the legacy scene helper, and all four G-code/no-light combinations.
- Mutation scope: production constants, helper, and floor selector. Test code,
  constructor, and adapter are excluded. All variants are compiled before running
  the tests; a compilation error is never counted as a detected behavior defect.

See [manifest](manifest.json), [stock output](stock.txt), [PR output](fixed.txt),
and [mutation analysis](mutations.md) for the recorded run.

## Limits and judging criterion

This is a function-level C++ proof. It does **not** execute an OpenGL context,
shader lighting, painted geometry, `GLVolume::simple_render`, LOD mesh selection,
render-color save/restore, no-light extruder-ID alpha encoding, PNG encoding, or the U1 display. In particular, testing
the extracted selector and call does not prove the complete caller path.
The existing full build evidence remains in the PR; no slicer production code was
changed for this proof. Physical U1 validation is still outstanding.

The [Phase 2 rules](https://forum.snapmaker.com/t/43732) explicitly judge technical
depth through verifiable regression results, parameter sources, and boundary
conditions. This evidence addresses that criterion. It does not satisfy the
separate physical-hardware part of Project Completeness, claim an award, or imply
that a successful software test proves a readable printer screen.
