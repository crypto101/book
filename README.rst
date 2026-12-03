======================
 Crypto 101: the book
======================

.. image:: https://github.com/crypto101/book/actions/workflows/ci.yml/badge.svg?branch=master
   :target: https://github.com/crypto101/book/actions/workflows/ci.yml?branch=master

This is the source repository for `Crypto 101`_, the introductory book
about cryptography by lvh_.

.. _`Crypto 101`: https://www.crypto101.io/
.. _lvh: https://twitter.com/lvh

License
=======

See the `LICENSE <LICENSE>`_ file.

Translations
============

English is the only edition currently included in automated releases.
Translation catalogs are not included in this checkout. See
`TRANSLATING.rst <TRANSLATING.rst>`_ for the preview and release workflow, and
`issue #372 <https://github.com/crypto101/book/issues/372>`_ for existing
translation efforts.

Building
========

Run ``make book`` in the root directory of the repository to convert the
source files into rendered versions of all supported formats.

Dependencies
------------

Use ``book-container`` to build and run the Linux toolchain. It detects
ready runtimes, preferring Podman and falling back to Apple's ``container``
on macOS. For runs, it selects a ready runtime that already has the book
image. It prints the selected runtime; normally no override is needed.
Docker Desktop is not required. Both runtimes use the same image recipe
in `containers/Containerfile <containers/Containerfile>`_.

On an Apple silicon Mac, install `Apple container
<https://github.com/apple/container>`_ and start its services:

.. code-block:: sh

   container system start

For `Podman <https://podman.io/docs/installation>`_ on macOS, initialize a
machine once with ``podman machine init`` if you do not already have one,
then start it with ``podman machine start``. Linux runs Podman directly;
no machine is needed. Use Podman 4.3 or newer for the wrapper's user mapping.

Build the toolchain image, then build the book:

.. code-block:: sh

   ./book-container build
   ./book-container run ./make-lang en html latexpdf epub

To select Podman explicitly on macOS, use the override for both commands:

.. code-block:: sh

   BOOK_CONTAINER_RUNTIME=podman ./book-container build
   BOOK_CONTAINER_RUNTIME=podman ./book-container run ./make-lang en html

The wrapper mounts this checkout at ``/repo`` and handles user mapping so
generated files remain writable by your host user. Apple container and
Podman have separate image stores: build once with each runtime you use.
The default image name is ``localhost/crypto101-book:latest``; set
``BOOK_CONTAINER_IMAGE`` to override it for both build and run.

The wrapper does not start or stop runtime services. Installed but stopped
runtimes are skipped during automatic detection. If none is usable, it
explains how to start a runtime and build the image. An explicit
``BOOK_CONTAINER_RUNTIME`` override bypasses detection, and a failing
build or command is never retried on another runtime.

Podman's ``applehv`` provider uses Apple's hypervisor to run its Linux VM.
It does not use the separate Apple ``container`` service or its image store.

Podman uses the project's empty ``containers/public-registry-auth.json``
by default because the base images are public. This avoids inheriting
unrelated registry credential helpers from an existing Docker setup. To
use authenticated pulls or a private mirror, set ``REGISTRY_AUTH_FILE``
to your own auth file. Keep credentials out of the project auth file.

For translated previews, replace ``en`` with a valid `Sphinx language code
<https://www.sphinx-doc.org/en/master/usage/configuration.html#confval-language>`_,
like ``fr``, ``ko`` or ``zh_CN`` and provide the corresponding catalogs.
Preview builds allow untranslated passages to fall back to English.

The Containerfile lists the dependencies for a native installation as well.
The legacy `Fedora recipe <containers/Containerfile.fedora>`_ is retained
for reference; it is not the supported build or covered by CI.

Releases and checks
-------------------

To run the publishing regression tests and package the English edition:

.. code-block:: sh

   ./book-container run python3 -m unittest discover -s tests -v
   ./book-container run ./build_release ./_release/

The release directory contains HTML, PDF, and EPUB artifacts. Translated
releases must be requested explicitly and pass catalog completeness checks;
see `TRANSLATING.rst <TRANSLATING.rst>`_.

CI uses Podman on Ubuntu 24.04 to build pull requests and pushes to
``master``. Tag pushes also publish a
GitHub release after the tests and book build succeed. Manual workflow runs
build downloadable artifacts without publishing a release.

Authoring
=========

See `CONTRIBUTING.rst <CONTRIBUTING.rst>`_ for contribution guidelines and
`STYLE.rst <STYLE.rst>`_ for the authoring and technical review guide.
