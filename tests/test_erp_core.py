from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from modules.cmdb_itsm.service import open_ticket, upsert_ci
from modules.edge_sync.db import connect_db, init_schema, integrity_ok
from modules.energy_grid.service import ensure_node, ingest_telemetry
from modules.swine_herd.service import herd_summary, record_feed_batch, register_animal

SCHEMAS_DIR = Path(__file__).resolve().parents[1] / "shared" / "schemas"


class WinRoseErpCoreTests(unittest.TestCase):
    def test_idempotent_events_and_integrity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test.db"
            conn = connect_db(db_path)
            init_schema(conn, SCHEMAS_DIR)

            r1 = register_animal(
                conn,
                animal_id="Jaltas-1550",
                tag_code="TAG-1550",
                sex="SOW",
                breed_code="F1-LLW",
                idempotency_key="idem-sow-1550",
            )
            r2 = register_animal(
                conn,
                animal_id="Jaltas-1550",
                tag_code="TAG-1550",
                sex="SOW",
                breed_code="F1-LLW",
                idempotency_key="idem-sow-1550",
            )
            self.assertTrue(r1["event_recorded"])
            self.assertFalse(r2["event_recorded"])

            record_feed_batch(
                conn,
                batch_id="FB-001",
                pen_code="PEN-01",
                feed_type="FORAGE_SUPPLEMENT",
                brand_or_forage="madre_de_agua",
                weight_kg=10.0,
            )
            summary = herd_summary(conn)
            self.assertEqual(summary["animals_count"], 1)
            self.assertEqual(summary["total_feed_kg"], 10.0)

            ensure_node(
                conn,
                node_id="BATT-LFP-01",
                node_role="BATTERY",
                nominal_v=12.8,
                location_zone="WORKSHOP_LAB",
            )
            t = ingest_telemetry(
                conn,
                reading_id="RD-001",
                node_id="BATT-LFP-01",
                voltage_v=11.9,
                soc_pct=15.0,
            )
            self.assertTrue(t["alert_triggered"])

            upsert_ci(
                conn,
                ci_id="CI-GW-01",
                ci_class="NETWORK",
                name="Edge Gateway",
                owner_role="NetOps",
            )
            open_ticket(
                conn,
                ticket_id="INC-001",
                ci_id="CI-GW-01",
                severity="P2",
                title="Battery low-SoC alert",
            )
            self.assertTrue(integrity_ok(conn))
            conn.close()


if __name__ == "__main__":
    unittest.main()
