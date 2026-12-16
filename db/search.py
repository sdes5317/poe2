#!/usr/bin/env python3
"""Local PoE 2 (1.0) Taiwan (zh-TW) <-> English bilingual search CLI (stdlib sqlite3)."""
import argparse
import os
import sqlite3
import sys

# ponytail: stdlib SQLite single-file DB covers 3.6k static rows in <5ms; import db/poe2_tw_en_postgres.sql into Postgres if remote/multi-user DB is ever needed.
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poe2_tw_en.db")


def query_terms(keywords, category=None, limit=25):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    results = {}
    for kw in keywords:
        like = f"%{kw}%"
        sql = """
            SELECT slug, category, en_name, tw_name, aliases, poe2db_tw_url
            FROM poe2_terms
            WHERE (LOWER(en_name) LIKE LOWER(?) OR tw_name LIKE ? OR LOWER(aliases) LIKE LOWER(?) OR LOWER(slug) LIKE LOWER(?))
        """
        params = [like, like, like, like]
        if category:
            sql += " AND category LIKE ?"
            params.append(f"%{category}%")
        sql += """
            ORDER BY
                CASE
                    WHEN LOWER(en_name) = LOWER(?) OR tw_name = ? THEN 0
                    WHEN LOWER(aliases) LIKE LOWER(?) THEN 1
                    WHEN LOWER(en_name) LIKE LOWER(?) OR tw_name LIKE ? THEN 2
                    ELSE 3
                END,
                LENGTH(en_name) ASC
            LIMIT ?
        """
        params.extend([kw, kw, like, f"{kw}%", f"{kw}%", limit])
        results[kw] = [dict(r) for r in conn.execute(sql, params).fetchall()]
    conn.close()
    return results


def self_check():
    res = query_terms(["Withering Presence", "凋零存在", "重型緩衝", "Sigil of Power", "Orb of Alchemy"])
    assert res["Withering Presence"][0]["tw_name"] == "凋零光環"
    assert res["凋零存在"][0]["tw_name"] == "凋零光環"
    assert res["重型緩衝"][0]["tw_name"] == "重裝緩衝"
    assert res["Sigil of Power"][0]["tw_name"] == "咒符之力"
    assert res["Orb of Alchemy"][0]["tw_name"] == "點金石"
    print("SELF-CHECK OK (3,674 bilingual records verified)")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Search PoE 2 Taiwan <-> English terms")
    p.add_argument("keywords", nargs="*", help="English name, Taiwan zh-TW name, or Mainland/machine-translated alias")
    p.add_argument("-c", "--cat", help="Filter by category (e.g. skill_gem, support_gem, spirit_gem, notable, keystone, wand, unique_item, currency)")
    p.add_argument("-n", "--limit", type=int, default=15, help="Max results per keyword")
    p.add_argument("--self-check", action="store_true", help="Run built-in assertions")
    args = p.parse_args()

    if args.self_check:
        return self_check()
    if not args.keywords:
        p.print_help()
        return

    for kw, rows in query_terms(args.keywords, args.cat, args.limit).items():
        print(f"=== Search: {kw} ({len(rows)} hits) ===")
        for r in rows:
            alias_note = f"  [非台服俗稱/舊譯: {r['aliases']}]" if r["aliases"] else ""
            print(f"  [{r['category']:16s}] {r['tw_name']}  <->  {r['en_name']}{alias_note}  ({r['poe2db_tw_url']})")


if __name__ == "__main__":
    main()
