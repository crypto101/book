==============================
 Maintenance and content queue
==============================

Reviewed on October 27, 2026 against checkout ``fdd5dbb`` and GitHub's open
issues. This is a working assessment, not a change to issue status. Issue
numbers link to the original reports; the source and rendered output must
be checked before treating an old report as current.

Maintenance in this change
==========================

* `#438 <https://github.com/crypto101/book/issues/438>`_: replace the old
  release action, enable tag triggers, update artifact actions, and give
  release write permission only to the release job.
* `#437 <https://github.com/crypto101/book/issues/437>`_: package English
  by default. Explicitly requested translations must have complete,
  non-fuzzy catalogs matching freshly extracted English templates.
  Catalog recovery and translator review remain necessary.
* `#419 <https://github.com/crypto101/book/issues/419>`_,
  `#436 <https://github.com/crypto101/book/issues/436>`_, and
  `#448 <https://github.com/crypto101/book/issues/448>`_: the old SVG
  converter uses only a source basename for its intermediate PDF. Two
  different ``Diagram.svg`` files overwrite the same PDF. Isolate
  conversion outputs by source path and test clean and incremental builds.
  Do not exchange the correct illustration references in the book source.
* `#423 <https://github.com/crypto101/book/issues/423>`_: fix the reported
  unexpected indentation and remove the unsupported theme option.
* `#434 <https://github.com/crypto101/book/issues/434>`_: remove negative
  vertical spacing that pushes advanced-box text outside its PDF frame.
  Remove the extension's interactive debugger so rendering errors fail
  unattended builds instead of opening a debugging session.

First content revisions
=======================

* `#432 <https://github.com/crypto101/book/issues/432>`_: explain a block
  as a fixed-length bit sequence; separate its possible values from block
  positions in a message. Work through an actual arrow in the existing
  diagram before introducing cycles. Explain fixed points explicitly.
* `#377 <https://github.com/crypto101/book/issues/377>`_: clarify that an
  RC4 permutation has one occurrence of each byte value. A value mapping
  to itself does not mean two indexes contain the same value.
* `#413 <https://github.com/crypto101/book/issues/413>`_: correct the
  5-pixel ECB example's reference, which points to the idealized random
  ciphertext instead of the 5-pixel image. The oversized figure layout
  reported in the same issue remains a separate rendering task.

Both revisions apply ``STYLE.rst`` to existing explanations. Their figures
and calculations should be reviewed with the rendered output.

Next focused content work
=========================

1. `#352 <https://github.com/crypto101/book/issues/352>`_: audit the CBC
   padding-oracle derivation with an executable worked example. Distinguish
   intermediate decryption output from plaintext, include the IV or previous
   ciphertext block, and cover false-positive padding responses. This is
   a correctness task and should precede broader chapter expansion.
2. `#226 <https://github.com/crypto101/book/issues/226>`_: introduce hash
   internal state before the length-extension explanation relies on it.
   Pair this with a worked attack rather than adding isolated definitions.
3. `#299 <https://github.com/crypto101/book/issues/299>`_: audit index
   notation at chapter boundaries. State whether a subscript denotes a
   bit, byte, or block; do not mechanically change all subscripts to powers.
4. `#92 <https://github.com/crypto101/book/issues/92>`_,
   `#93 <https://github.com/crypto101/book/issues/93>`_, and
   `#94 <https://github.com/crypto101/book/issues/94>`_: plan the password
   KDF material together, including an assessment of Argon2 coverage.
   Establish current guidance and sources before filling the old stubs.
5. TLS: scope a current handshake explanation and separate it from the
   historical attack survey. Review the older session-resumption and
   forward-secrecy issues together rather than writing disconnected sections.

Rendering and translation follow-ups
====================================

* `#439 <https://github.com/crypto101/book/issues/439>`_: test EPUB math
  and figure sizing on a small-screen reader, including Kindle conversion.
  A desktop HTML preview is insufficient to resolve this report.
* `#372 <https://github.com/crypto101/book/issues/372>`_ and
  `#362 <https://github.com/crypto101/book/issues/362>`_: recover existing
  catalogs, identify language maintainers, and trial a complete source-edit
  to translation-review cycle. ``TRANSLATING.rst`` now documents the local
  workflow, but does not replace the community's review process.

The local PDF build also reports duplicate subfigure labels, an oversized
float, missing visible-space and multiplication glyphs, and a missing
italic font shape. Track these separately from the converted-image
collision. A successful build is not a claim that all layout is repaired.

Validation of this change
=========================

The Ubuntu container builds and packages HTML, PDF, and EPUB on arm64.
Publishing and runtime-wrapper tests pass with both Apple
``container`` and Podman. The same-basename regression fails with the
original converter and passes with the replacement, including an
incremental rebuild. Real gettext extraction produces 20 chapter templates.
Workflow linting, shell checks, and the new documentation's markup checks
pass. The revised block-cipher pages, OAEP and Dual_EC_DRBG diagrams, and
the corrected advanced box were visually inspected in the PDF.

The Fedora recipe received matching dependency and native-init changes
but was not built. GitHub publication itself has not been exercised.

The build recipe now lives in ``containers/Containerfile``. The
``book-container`` wrapper detects ready runtimes, preferring Podman and
falling back to Apple ``container`` on macOS. Runs also check image
availability. An explicit runtime override is supported. CI uses Podman on Ubuntu
24.04. Runtime tests cover argument forwarding, paths with spaces, user
mapping, selection, and failure propagation.

Both runtimes built the shared arm64 image locally and packaged all three
book formats. Podman's bind-mount write access was
verified with the runner user mapping. On this machine, the Podman image
build needed a temporary empty registry auth file to bypass an unrelated
Google credential-helper error. The wrapper now defaults to the project's
empty public-registry auth file, while preserving an explicit
``REGISTRY_AUTH_FILE`` override. No saved credentials were changed.

Reports to re-check before writing new content
==============================================

`#409 <https://github.com/crypto101/book/issues/409>`_ describes a missing
extended Euclidean algorithm section. That section is already present in
``src/appendices.rst`` (added by commit ``b606a81``). Review it for clarity
and examples rather than inserting another explanation. Likewise, the
existence of build documentation now makes parts of
`#263 <https://github.com/crypto101/book/issues/263>`_ historical; remaining
reproducibility problems should be identified with a current build.
