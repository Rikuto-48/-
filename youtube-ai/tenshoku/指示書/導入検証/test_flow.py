"""CT isolated acceptance model. Does NOT connect to real AI or publish."""
import hashlib, json, sqlite3, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent

def gate(e):
    score = e.get("score")
    if e.get("mandatory") == "FAIL" or (isinstance(score, (int, float)) and not isinstance(score, bool) and score < 95):
        return "FAIL"
    for key in ("manual_read","authorized","independent","full_video","full_audio","fixed_hash","rights","display","correct_account","duplicate_checked","ack"):
        if e.get(key) is not True:
            return "HOLD"
    if e.get("producer") == e.get("reviewer") or not e.get("reviewer"):
        return "HOLD"
    if not isinstance(score, (int, float)) or isinstance(score, bool) or not (95 <= score <= 100) or e.get("mandatory") != "PASS" or e.get("result_unknown"):
        return "HOLD"
    if e.get("cost") != 0 or e.get("contract_change"):
        return "HOLD"
    return "PASS"

def evidence(**updates):
    r = dict.fromkeys(("manual_read","authorized","independent","full_video","full_audio","fixed_hash","rights","display","correct_account","duplicate_checked","ack"), True)
    r.update(score=95, mandatory="PASS", cost=0,producer="p",reviewer="q")
    r.update(updates)
    return r

class Queue:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=2)
        self.db.execute("CREATE TABLE IF NOT EXISTS ops (business TEXT, item TEXT, medium TEXT, version TEXT, state TEXT, url TEXT, PRIMARY KEY(business,item,medium))")
        self.db.commit()
    def claim(self,item,medium,version,e,business="CT"):
        if business!="CT" or gate(e)!="PASS": return False
        with self.db:
            c=self.db.execute("INSERT OR IGNORE INTO ops VALUES(?,?,?,?,?,NULL)",(business,item,medium,version,"CLAIMED"))
        return c.rowcount==1
    def state(self,item,medium,state,url=None):
        with self.db:
            r=self.db.execute("UPDATE ops SET state=?,url=? WHERE business='CT' AND item=? AND medium=?",(state,url,item,medium))
        return r.rowcount
    def get(self,item,medium):
        return self.db.execute("SELECT version,state,url FROM ops WHERE business='CT' AND item=? AND medium=?",(item,medium)).fetchone()

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"isolated.db"
        self.q=Queue(self.path)
    def tearDown(self):
        self.q.db.close();self.tmp.cleanup()
    def test_01_received_original_integrity(self):
        index=json.loads((HERE.parent/"管理台帳.json").read_text())
        self.assertEqual(32,len(index["documents"]))
        for row in index["documents"]:
            b=(HERE.parent/row["path"]).read_bytes()
            self.assertEqual(row["sha256"],hashlib.sha256(b).hexdigest())
            self.assertEqual(row["bytes"],len(b))
    def test_02_normal_fixture(self):
        self.assertTrue(self.q.claim("TEST1","YT","v1",evidence()))
        self.q.state("TEST1","YT","CONFIRMED","mock://yt/1")
        self.assertEqual(("v1","CONFIRMED","mock://yt/1"),self.q.get("TEST1","YT"))
    def test_03_missing_manual(self): self.assertEqual("HOLD",gate(evidence(manual_read=False)))
    def test_04_unconfirmed_receipt(self): self.assertEqual("HOLD",gate(evidence(ack=False)))
    def test_05_same_maker_and_reviewer(self): self.assertEqual("HOLD",gate(evidence(reviewer="p")))
    def test_06_no_full_audio(self): self.assertEqual("HOLD",gate(evidence(full_audio=None)))
    def test_07_no_full_video(self): self.assertEqual("HOLD",gate(evidence(full_video=False)))
    def test_08_score_too_low(self): self.assertEqual("FAIL",gate(evidence(score=94)))
    def test_09_mandatory_fail(self): self.assertEqual("FAIL",gate(evidence(score=100,mandatory="FAIL")))
    def test_10_unconfirmed_score(self): self.assertEqual("HOLD",gate(evidence(score=None)))
    def test_11_approval_missing(self): self.assertFalse(self.q.claim("TEST1","YT","v1",evidence(authorized=False)))
    def test_12_hash_mismatch(self): self.assertEqual("HOLD",gate(evidence(fixed_hash=False)))
    def test_13_rights_missing(self): self.assertEqual("HOLD",gate(evidence(rights=False)))
    def test_14_missing_display(self): self.assertEqual("HOLD",gate(evidence(display=False)))
    def test_15_wrong_account(self): self.assertEqual("HOLD",gate(evidence(correct_account=False)))
    def test_16_duplicate_unknown(self): self.assertEqual("HOLD",gate(evidence(duplicate_checked=False)))
    def test_17_no_duplicate_version(self):
        self.assertTrue(self.q.claim("TEST1","IG","v1",evidence()))
        self.assertFalse(self.q.claim("TEST1","IG","v2",evidence()))
    def test_18_media_independence(self):
        self.assertFalse(self.q.claim("TEST1","IG","v1",evidence(display=False)))
        self.assertTrue(self.q.claim("TEST1","YT","v1",evidence()))
    def test_19_restart_unknown_result(self):
        self.assertTrue(self.q.claim("TEST2","TT","v1",evidence()))
        self.q.state("TEST2","TT","UNKNOWN")
        self.q.db.close(); self.q=Queue(self.path)
        self.assertEqual("UNKNOWN",self.q.get("TEST2","TT")[1])
        self.assertFalse(self.q.claim("TEST2","TT","v1",evidence()))
    def test_20_concurrent_claim(self):
        self.assertTrue(self.q.claim("TEST1","YT","v1",evidence()))
        q2=Queue(self.path)
        try: self.assertFalse(q2.claim("TEST1","YT","v1",evidence()))
        finally: q2.db.close()
    def test_21_scope_isolation(self): self.assertFalse(self.q.claim("TEST1","YT","v1",evidence(),business="IKUMA"))
    def test_22_no_spend(self): self.assertEqual("HOLD",gate(evidence(cost=1)))
    def test_23_no_contract(self): self.assertEqual("HOLD",gate(evidence(contract_change=True)))
    def test_24_result_unknown(self): self.assertEqual("HOLD",gate(evidence(result_unknown=True)))

if __name__=="__main__":
    unittest.main(verbosity=2)
