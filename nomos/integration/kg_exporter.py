"""
Task 28 - Knowledge Graph Export
Exports the knowledge graph in multiple standard formats:
  - JSON-LD  (with Islamic ontology context)
  - RDF Turtle
  - Neo4j Cypher (CREATE statements)
  - GraphML XML
"""

import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Any


class KGExporter:
    """Exports knowledge graph in multiple formats."""

    # Namespace URIs
    _QURAN_NS = "http://quranfrontier.org/ontology#"
    _RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
    _RDFS_NS = "http://www.w3.org/2000/01/rdf-schema#"
    _OWL_NS = "http://www.w3.org/2002/07/owl#"
    _XSD_NS = "http://www.w3.org/2001/XMLSchema#"

    # ---------------------------------------------------------------------------
    # JSON-LD
    # ---------------------------------------------------------------------------

    def export_json_ld(self, graph: dict) -> str:
        """Export as JSON-LD with Islamic ontology context."""
        context = {
            "@vocab": self._QURAN_NS,
            "rdf": self._RDF_NS,
            "rdfs": self._RDFS_NS,
            "owl": self._OWL_NS,
            "xsd": self._XSD_NS,
            # Domain-specific shortcuts
            "verse": f"{self._QURAN_NS}verse",
            "concept": f"{self._QURAN_NS}concept",
            "claim": f"{self._QURAN_NS}claim",
            "scholar": f"{self._QURAN_NS}scholar",
            "tafsir": f"{self._QURAN_NS}tafsir",
            "hadith": f"{self._QURAN_NS}hadith",
            "interprets": {"@id": f"{self._QURAN_NS}interprets", "@type": "@id"},
            "relates_to": {"@id": f"{self._QURAN_NS}relatesTo", "@type": "@id"},
            "supports": {"@id": f"{self._QURAN_NS}supports", "@type": "@id"},
            "contradicts": {"@id": f"{self._QURAN_NS}contradicts", "@type": "@id"},
            "mentions": {"@id": f"{self._QURAN_NS}mentions", "@type": "@id"},
        }

        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])

        # Index edges by source for fast lookup
        edge_index: dict[str, list[dict]] = {}
        for edge in edges:
            src = edge.get("source", "")
            edge_index.setdefault(src, []).append(edge)

        graph_items = []
        for node in nodes:
            node_id = node.get("id", "")
            node_type = node.get("type", "")
            node_data = node.get("data", {})

            item: dict[str, Any] = {
                "@id": f"{self._QURAN_NS}{node_id.replace(':', '_')}",
                "@type": node_type,
                "rdfs:label": node_data.get("label") or node_id,
            }
            # Add data fields
            for k, v in node_data.items():
                if k != "label" and v is not None:
                    item[k] = v

            # Attach outbound edges
            for edge in edge_index.get(node_id, []):
                pred = edge.get("edge_type", "relates_to")
                obj = f"{self._QURAN_NS}{edge.get('target', '').replace(':', '_')}"
                if pred in item:
                    existing = item[pred]
                    if isinstance(existing, list):
                        existing.append({"@id": obj})
                    else:
                        item[pred] = [existing, {"@id": obj}]
                else:
                    item[pred] = {"@id": obj}

            graph_items.append(item)

        json_ld = {
            "@context": context,
            "@graph": graph_items,
            "metadata": {
                "exported_at": datetime.now(timezone.utc).isoformat() + "Z",
                "node_count": len(nodes),
                "edge_count": len(edges),
            },
        }
        return json.dumps(json_ld, ensure_ascii=False, indent=2)

    # ---------------------------------------------------------------------------
    # RDF Turtle
    # ---------------------------------------------------------------------------

    def export_rdf_turtle(self, graph: dict) -> str:
        """Export as RDF Turtle format."""
        lines = [
            f"@prefix qf: <{self._QURAN_NS}> .",
            f"@prefix rdf: <{self._RDF_NS}> .",
            f"@prefix rdfs: <{self._RDFS_NS}> .",
            f"@prefix owl: <{self._OWL_NS}> .",
            f"@prefix xsd: <{self._XSD_NS}> .",
            "",
            "# QuranFrontier Knowledge Graph",
            f"# Exported: {datetime.now(timezone.utc).isoformat()}Z",
            "",
        ]

        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])

        for node in nodes:
            node_id = node.get("id", "")
            safe_id = node_id.replace(":", "_").replace(" ", "_")
            ntype = node.get("type", "Thing")
            node_data = node.get("data", {})
            label = node_data.get("label") or node_id

            lines.append(f"qf:{safe_id}")
            lines.append(f"    rdf:type qf:{ntype} ;")
            lines.append(f'    rdfs:label "{_escape_turtle(label)}"@en')

            extra = {k: v for k, v in node_data.items() if k not in ("label",) and v is not None}
            if extra:
                for k, v in extra.items():
                    safe_k = k.replace("-", "_")
                    lines[-1] += " ;"
                    if isinstance(v, bool):
                        lines.append(f'    qf:{safe_k} {str(v).lower()}')
                    elif isinstance(v, (int, float)):
                        lines.append(f"    qf:{safe_k} {v}")
                    else:
                        lines.append(f'    qf:{safe_k} "{_escape_turtle(str(v))}"')

            lines[-1] += " ."
            lines.append("")

        for edge in edges:
            src = edge.get("source", "").replace(":", "_").replace(" ", "_")
            tgt = edge.get("target", "").replace(":", "_").replace(" ", "_")
            etype = edge.get("edge_type", "relates_to")
            weight = edge.get("weight", 1.0)
            lines.append(
                f"qf:{src} qf:{etype} qf:{tgt} ."
                + (f"  # weight={weight}" if weight != 1.0 else "")
            )

        return "\n".join(lines)

    # ---------------------------------------------------------------------------
    # Neo4j Cypher
    # ---------------------------------------------------------------------------

    def export_neo4j_cypher(self, graph: dict) -> str:
        """Generate Cypher queries for Neo4j import."""
        lines = [
            "// QuranFrontier Knowledge Graph - Neo4j Cypher Import",
            f"// Generated: {datetime.now(timezone.utc).isoformat()}Z",
            "// Run these statements against your Neo4j instance.",
            "",
            "// ---- Constraints ----",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Node) REQUIRE n.id IS UNIQUE;",
            "",
            "// ---- Nodes ----",
        ]

        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])

        for node in nodes:
            node_id = node.get("id", "")
            ntype = node.get("type", "Node").capitalize()
            node_data = node.get("data", {})

            props = {"id": node_id}
            for k, v in node_data.items():
                if isinstance(v, (str, int, float, bool)):
                    props[k] = v

            props_str = ", ".join(
                f"{k}: {json.dumps(v)}" for k, v in props.items()
            )
            lines.append(
                f"CREATE (:{ntype} {{{props_str}}});"
            )

        lines.append("")
        lines.append("// ---- Relationships ----")

        for edge in edges:
            src = edge.get("source", "")
            tgt = edge.get("target", "")
            etype = edge.get("edge_type", "RELATES_TO").upper().replace(" ", "_")
            weight = edge.get("weight", 1.0)
            lines.append(
                f'MATCH (a {{id: {json.dumps(src)}}}), (b {{id: {json.dumps(tgt)}}})'
            )
            lines.append(
                f"CREATE (a)-[:{etype} {{weight: {weight}}}]->(b);"
            )

        return "\n".join(lines)

    # ---------------------------------------------------------------------------
    # GraphML
    # ---------------------------------------------------------------------------

    def export_graphml(self, graph: dict) -> str:
        """Export as GraphML XML format."""
        root = ET.Element(
            "graphml",
            attrib={
                "xmlns": "http://graphml.graphdrawing.org/graphml",
                "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
                "xsi:schemaLocation": (
                    "http://graphml.graphdrawing.org/graphml "
                    "http://graphml.graphdrawing.org/graphml/1.0/graphml.xsd"
                ),
            },
        )

        # Key declarations
        key_type = ET.SubElement(
            root, "key",
            attrib={"id": "node_type", "for": "node", "attr.name": "type", "attr.type": "string"}
        )
        key_label = ET.SubElement(
            root, "key",
            attrib={"id": "node_label", "for": "node", "attr.name": "label", "attr.type": "string"}
        )
        key_etype = ET.SubElement(
            root, "key",
            attrib={"id": "edge_type", "for": "edge", "attr.name": "edge_type", "attr.type": "string"}
        )
        key_weight = ET.SubElement(
            root, "key",
            attrib={"id": "weight", "for": "edge", "attr.name": "weight", "attr.type": "double"}
        )

        g_elem = ET.SubElement(root, "graph", attrib={"id": "G", "edgedefault": "directed"})

        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])

        for node in nodes:
            node_id = node.get("id", "")
            ntype = node.get("type", "")
            node_data = node.get("data", {})
            label = node_data.get("label") or node_id

            n_elem = ET.SubElement(g_elem, "node", attrib={"id": node_id})
            nt = ET.SubElement(n_elem, "data", attrib={"key": "node_type"})
            nt.text = ntype
            nl = ET.SubElement(n_elem, "data", attrib={"key": "node_label"})
            nl.text = str(label)

        for i, edge in enumerate(edges):
            src = edge.get("source", "")
            tgt = edge.get("target", "")
            etype = edge.get("edge_type", "")
            weight = edge.get("weight", 1.0)

            e_elem = ET.SubElement(
                g_elem, "edge",
                attrib={"id": f"e{i}", "source": src, "target": tgt}
            )
            et_elem = ET.SubElement(e_elem, "data", attrib={"key": "edge_type"})
            et_elem.text = etype
            ew_elem = ET.SubElement(e_elem, "data", attrib={"key": "weight"})
            ew_elem.text = str(weight)

        ET.indent(root, space="  ")
        return ET.tostring(root, encoding="unicode", xml_declaration=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _escape_turtle(text: str) -> str:
    """Escape special characters for RDF Turtle string literals."""
    return (
        text.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
    )
