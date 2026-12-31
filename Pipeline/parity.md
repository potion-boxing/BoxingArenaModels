# Independent release comparison

Use trusted, digest-verified release ZIPs and fresh builds. Run the comparison in a separate Python process. Install UnityPy 1.26.2 in the verification environment for KK, KKS and HS2. Other targets use only the Python standard library. The comparator selects UnityPy's Python reader because its optional native accelerator can crash while reading consecutive Unity 5.x bundles on Windows.

```powershell
py -3 -m pip install UnityPy==1.26.2
py -3 -m unittest Pipeline.test_parity
py -3 Pipeline/parity.py .work/baseline/kk/SkylineBoxing-KK-Studio-1.6.2.zip Games/Koikatsu/Builds/SkylineBoxing-KK-Studio-1.6.2.zip
```

The command prints JSON and exits with 0 for a match or 1 for differences. Python callers can use `Pipeline.parity.compare(baseline, candidate)`. Check `ok` and `differences`. The report counts byte-identical entries, lists each normalized entry, counts nested archives and records the two SHA-256 digests of changed files in baseline-first order.

- ZIPs, zipmods and PMPs are compared recursively by case-sensitive member path. Archive order, compression and timestamps are immaterial. Duplicates, unreadable entries, symlinks, missing paths and extra paths fail comparison.
- DLLs and XP5 add-ons retain all code and resources during comparison. Known build metadata exceptions include COFF and debug timestamps, the single module GUID and its legacy compiler-generated type suffix, CodeView identifiers and PDB checksums. The Boards helper additionally checks the paired Git version suffix and debug path layout before removing build-specific values. A changed instruction or a changed asset remains a difference.
- Unity bundles are compared as typed object graphs. Meshes, shaders, textures, text assets and MonoScripts retain their raw payload hashes. Other objects retain their decoded fields and ordered references. Iterative labeling must produce a one-to-one correspondence, followed by an exact comparison of the mapped values and edges. The KK list may permute independent single-entry preloads only when every container still points to its corresponding asset. Ambiguous mappings and unsupported bundle layouts fail.

This checks distributed content. It does not establish identical archive bytes, authenticate an untrusted baseline or verify gameplay in a running client.
