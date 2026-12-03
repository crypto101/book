"""Keep SVG conversion outputs distinct on Sphinx versions using basenames.

Sphinx 4.3 writes both OAEP/Diagram.svg and Dual_EC_DRBG/Diagram.svg to
doctrees/images/Diagram.pdf. Isolate each source in its own directory so the
later conversion cannot replace the earlier figure (issues #419 and #436).
"""

from hashlib import sha256
from pathlib import Path

from sphinxcontrib.rsvgconverter import RSVGConverter


class UniqueRSVGConverter(RSVGConverter):
    @property
    def imagedir(self):
        return str(Path(super().imagedir) / self._source_digest)

    def handle(self, node):
        # Hash the source URI, not its basename or its translated caption.
        candidates = node["candidates"]
        source = candidates.get("image/svg+xml", candidates.get("*"))
        self._source_digest = sha256(source.encode("utf-8")).hexdigest()
        super().handle(node)


def setup(app):
    app.add_post_transform(UniqueRSVGConverter)
    app.add_config_value("rsvg_converter_bin", "rsvg-convert", "env")
    app.add_config_value("rsvg_converter_args", [], "env")
    return {
        "version": "1.0",
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
